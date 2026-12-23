# See LICENSE for licensing information.
#
# Copyright (c) 2016-2024 Regents of the University of California and The Board
# of Regents for the Oklahoma Agricultural and Mechanical College
# (acting for and on behalf of Oklahoma State University)
# All rights reserved.
#
import warnings
import numpy as np
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, ConstantKernel, WhiteKernel, Matern, RationalQuadratic, DotProduct
from openram import debug
from .analytical_util import *
from .regression_model import regression_model

# the anisotropic RBF and these bounds were selected most often by the nested cross validation
name_kernel = "RBF"
bounds_sigma_n = (0.1, 10)
# restarts are kept low to stay near the one second that the analytical models need for a characterization
# each restart has the chance to find a better local optimum but it costs a lot of time
n_restarts_optimizer = 0

# the noise level is a variance, so the geometric mean of its bounds is sigma_n_min*sigma_n_max
kernel_factories = {
    "RBF": lambda n_inputs, sigma_n_min, sigma_n_max:
        ConstantKernel(1.0) * RBF(np.ones(n_inputs))
        + WhiteKernel(sigma_n_min * sigma_n_max, (sigma_n_min**2, sigma_n_max**2)),
    "Matern_u=2.5": lambda n_inputs, sigma_n_min, sigma_n_max:
        ConstantKernel(1.0) * Matern(np.ones(n_inputs), nu=2.5)
        + WhiteKernel(sigma_n_min * sigma_n_max, (sigma_n_min**2, sigma_n_max**2)),
    "RationalQuadratic_iso": lambda n_inputs, sigma_n_min, sigma_n_max:
        ConstantKernel(1.0) * RationalQuadratic()
        + WhiteKernel(sigma_n_min * sigma_n_max, (sigma_n_min**2, sigma_n_max**2)),
    "DotProduct+RBF": lambda n_inputs, sigma_n_min, sigma_n_max:
        ConstantKernel(1.0) * DotProduct() + ConstantKernel(1.0) * RBF(np.ones(n_inputs))
        + WhiteKernel(sigma_n_min * sigma_n_max, (sigma_n_min**2, sigma_n_max**2)),
}


# only relevant for categorize_columns()
def all_entries_approximately_equal(values, tolerance_absolute=1e-10):
    """Returns whether all values differ by at most the tolerance."""
    debug.check(tolerance_absolute >= 0, "The tolerance must be equal to or greater than zero.")
    if len(values) == 0:
        return True
    return np.abs(np.max(values) - np.min(values)) <= tolerance_absolute


def categorize_columns(features, labels, tolerance_absolute=1e-10):
    """
    Splits the input columns into the ones with no evidence, with no effect and with an
    effect. A group is one combination of all other inputs. A column has no evidence if
    it never varies within a group, and no effect if the output is constant in every group.
    """
    index_no_evidence, index_no_effect, index_effect = [], [], []
    n_columns = features.shape[1]
    for index_column in range(n_columns):
        index_other = [i for i in range(n_columns) if i != index_column]
        if index_other:
            _, array_group = np.unique(features[:, index_other], axis=0, return_inverse=True)
            array_group = np.asarray(array_group).ravel()
        else:
            array_group = np.zeros(len(labels), dtype=int)
        list_is_in_group = [array_group == i for i in range(int(np.max(array_group)) + 1)]

        # Does the column vary while every other column is fixed?
        has_evidence = False
        for is_in_group in list_is_in_group:
            if not all_entries_approximately_equal(features[is_in_group, index_column], tolerance_absolute):
                has_evidence = True
                break
        if not has_evidence:
            index_no_evidence.append(index_column)
            continue

        # Is the output the same within every group?
        is_same_output = True
        for is_in_group in list_is_in_group:
            if not all_entries_approximately_equal(labels[is_in_group], tolerance_absolute):
                is_same_output = False
                break
        if is_same_output:
            index_no_effect.append(index_column)
        else:
            index_effect.append(index_column)

    return index_no_evidence, index_no_effect, index_effect


def get_index_columns_to_keep(features, labels, tolerance_absolute=1e-10):
    """Returns the columns that vary and that are not known to have no effect."""
    index_varying = [i for i in range(features.shape[1]) if len(np.unique(features[:, i])) > 1]
    index_no_evidence, _, index_effect = categorize_columns(features[:, index_varying],
                                                            labels,
                                                            tolerance_absolute)
    return [index_varying[i] for i in sorted(index_no_evidence + index_effect)]


def remove_duplicate_rows(features, labels):
    """Removes the rows that are identical in both the features and the label."""
    data_unique = np.unique(np.column_stack([features, labels]), axis=0)
    return data_unique[:, :-1], data_unique[:, -1]


# no implementation of score() because it is never called in the current codebase
class fitted_gaussian_process:
    """A fitted regressor together with the scaling that was derived from its training data."""

    def __init__(self, regressor, index_columns, mean_X, std_X, mean_y):
        self.regressor = regressor
        self.index_columns = index_columns
        self.mean_X = mean_X
        self.std_X = std_X
        self.mean_y = mean_y

    def standardize_features(self, features):
        """Selects the trained columns and standardizes them with the training statistics."""
        return (np.asarray(features)[:, self.index_columns] - self.mean_X) / self.std_X

    def predict(self, features, return_std=False):
        """Predicts the centered output and adds the training mean back on."""
        if not return_std:
            return self.regressor.predict(self.standardize_features(features)) + self.mean_y
        mean_predicted, sigma_predicted = self.regressor.predict(self.standardize_features(features),
                                                                 return_std=True)
        return mean_predicted + self.mean_y, sigma_predicted


class gaussian_process(regression_model):

    def __init__(self, sram, spfile, corner, scaling_method=domain_knowledge_scaling()):
        super().__init__(sram, spfile, corner, scaling_method)

    # regression_model.cross_validation() is only possible with isotropic kernels
    # TODO - use regression_model.nested_cross_validation() for anisotropic kernels instead
    def get_model(self, num_inputs=1):
        """
        Returns an unfitted regressor with one length scale per input. The default is
        isotropic, since the base class calls this without the number of inputs.
        """
        sigma_n_min, sigma_n_max = bounds_sigma_n
        kernel = kernel_factories[name_kernel](num_inputs, sigma_n_min, sigma_n_max)
        return GaussianProcessRegressor(kernel=kernel,
                                        normalize_y=False,
                                        n_restarts_optimizer=n_restarts_optimizer,
                                        random_state=0)

    # fitting the model without predicting anything
    # store information about mean etc. as well
    def generate_model(self, features, labels):
        """
        Supervised training of one Gaussian Process. The columns without an effect are
        dropped, the duplicated rows are removed and the output is centered, all of which
        is derived from the training data only.
        """
        # preprocessing
        num_inputs_original = features.shape[1]
        index_columns = get_index_columns_to_keep(features, labels)
        num_inputs = len(index_columns)
        debug.check(num_inputs > 0, "No input of the training data has an effect.")
        features, labels = remove_duplicate_rows(features[:, index_columns], labels)
        debug.info(2, "Fitting {0} samples with {1} of {2} inputs".format(len(labels),
                                                                          num_inputs,
                                                                          num_inputs_original))

        mean_X, std_X = features.mean(axis=0), features.std(axis=0)
        mean_y = labels.mean()

        regressor = self.get_model(num_inputs)
        with warnings.catch_warnings(record=True) as list_warning:
            warnings.simplefilter("always")
            regressor.fit((features - mean_X) / std_X, labels - mean_y)
        for warning_fit in list_warning:
            debug.info(2, "{0}: {1}".format(warning_fit.category.__name__, warning_fit.message))

        return fitted_gaussian_process(regressor, index_columns, mean_X, std_X, mean_y)

    def model_prediction(self, model, features):
        """Have the model predict the mean of the output."""
        return model.predict(features)

    def model_prediction_std(self, model, features):
        """Have the model predict the standard deviation, in the space it was fitted in."""
        _, sigma_predicted = model.predict(features, return_std=True)
        return sigma_predicted