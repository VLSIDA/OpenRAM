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
from openram import debug, OPTS
from .analytical_util import *
from .regression_model import regression_model, data_path

# the anisotropic RBF was selected most often by the nested cross validation
# and the bounds for sigma_n were chosen by +- 2 sigma bands
dict_hyperparameters = {"freepdk45": {"name_kernel": "RBF", "bounds_sigma_n": (0.1, 10)},
                        "scn4m_subm": {"name_kernel": "RBF", "bounds_sigma_n": (0.2, 10)},
                        "default": {"name_kernel": "RBF", "bounds_sigma_n": (0.1, 10)}}
# restarts are kept low to stay near the one second that the analytical models need for a characterization
# each restart has the chance to find a better local optimum but it costs a lot of time
n_restarts_optimizer = 0

# the search space of the nested cross validation
list_bounds_sigma_n = [(0.01, 1), (0.05, 1), (0.1, 10), (0.2, 10), (0.7, 10)]
# the columns that a model predicts, so every other column is an input
names_column_output = ["rise_delay", "fall_delay", "rise_slew", "fall_slew",
                       "write1_power", "write0_power", "read1_power", "read0_power",
                       "leakage_power"]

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


def get_bounds_sigma_n():
    """
    Returns the sigma_n bounds of the current technology that covers the +- 2 sigma interval best
    or the default ones for an unlisted technology.
    """
    return dict_hyperparameters.get(OPTS.tech_name, dict_hyperparameters["default"])["bounds_sigma_n"]

def get_name_kernel():
    """
    Returns the kernel of the current technology or the default one if the technology is not
    listed.
    """
    name_kernel = dict_hyperparameters.get(OPTS.tech_name, dict_hyperparameters["default"])["name_kernel"]
    debug.check(name_kernel in kernel_factories, "Unknown kernel {0}, use one of {1}.".format(name_kernel, list(kernel_factories)))
    return name_kernel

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
            array_group = array_group.ravel()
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

# loss function that considers not only the deviation but the variance as well
def calculate_negative_log_predictive_probability(y_true, y_predicted, sigma_predicted):
    """Returns the negative log predictive probability of every point (Rasmussen eq. 2.34)."""
    variance = sigma_predicted ** 2
    return 0.5 * np.log(variance) + (y_true - y_predicted)**2 / (2 * variance) \
           + 0.5 * np.log(2 * np.pi)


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
        sigma_n_min, sigma_n_max = get_bounds_sigma_n()
        kernel = kernel_factories[get_name_kernel()](num_inputs, sigma_n_min, sigma_n_max)
        return GaussianProcessRegressor(kernel=kernel,
                                        normalize_y=False,
                                        n_restarts_optimizer=n_restarts_optimizer,
                                        random_state=0)

    def generate_model(self, features, labels):
        """Supervised training of one Gaussian Process with the selected kernel."""
        return self.fit_model(features, labels)

    # fitting the model without predicting anything
    # store information about mean etc. as well
    def fit_model(self, features, labels, name_kernel=None,
                  bounds_sigma_n=None, n_restarts=n_restarts_optimizer):
        """
        Fits one Gaussian Process. The columns without an effect are dropped, the duplicated
        rows are removed and the output is centered, all derived from the training data only.
        """
        if bounds_sigma_n is None:
            bounds_sigma_n = get_bounds_sigma_n()
        if name_kernel is None:
            name_kernel = get_name_kernel()

        # preprocessing
        # - by removing columns that have no effect
        # - by deleting duplicated rows
        # - note: transformation is done one level up in train_models() of regression_model.py
        #         the inverse is applied in get_predictions() of regression_model.py
        #         the transformation rules are placed in analytical_util.py
        num_inputs_original = features.shape[1]
        index_columns = get_index_columns_to_keep(features, labels)
        num_inputs = len(index_columns)
        debug.check(num_inputs > 0, "No input of the training data has an effect.")
        features, labels = remove_duplicate_rows(features[:, index_columns], labels)
        debug.info(2, "Fitting {0} samples with {1} of {2} inputs".format(len(labels),
                                                                         num_inputs,
                                                                         num_inputs_original))

        # calculate values for standardization, centering, and calculating the predicted values
        mean_X, std_X = features.mean(axis=0), features.std(axis=0)
        mean_y = labels.mean()

        kernel = kernel_factories[name_kernel](num_inputs, *bounds_sigma_n)
        regressor = GaussianProcessRegressor(kernel=kernel,
                                             normalize_y=False,
                                             n_restarts_optimizer=n_restarts,
                                             random_state=0)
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

    # only the Gaussian Process needs this, since the hyperparameters of the other models are
    # hardcoded and since the nlpp score needs a predictive standard deviation
    def nested_cross_validation(self, test_only=None,
                                n_splits=10,
                                n_splits_inner=10,
                                dict_kernel_factories=kernel_factories,
                                list_bounds_sigma_n=list_bounds_sigma_n,
                                n_restarts_optimizer_outer=10,
                                n_restarts_optimizer_inner=2,
                                grouped_k_fold=True,
                                shuffled_k_fold=True,
                                state_random_k_fold=0,
                                state_random_k_fold_inner=1,
                                loss_function=calculate_negative_log_predictive_probability,
                                per="per_fold",
                                scoring="relative_error_original"):
        """
        Estimates the error of the whole procedure instead of the error of one model. The
        inner folds select the kernel and the noise bounds on the training data of an outer
        fold, which that outer fold then scores exactly once.
        """
        debug.check(scoring in names_scoring, "Unknown scoring {0}, use one of {1}.".format(scoring, names_scoring))
        if isinstance(test_only, str):
            test_only = [test_only]
        if test_only is None:
            test_only = [name for name in get_data_names(data_path) if name in names_column_output]

        model_scores = {}
        for name_column_output in test_only:
            model_scores[name_column_output] = self.nested_cross_validation_output(
                name_column_output,
                n_splits=n_splits,
                n_splits_inner=n_splits_inner,
                dict_kernel_factories=dict_kernel_factories,
                list_bounds_sigma_n=list_bounds_sigma_n,
                n_restarts_optimizer_outer=n_restarts_optimizer_outer,
                n_restarts_optimizer_inner=n_restarts_optimizer_inner,
                grouped_k_fold=grouped_k_fold,
                shuffled_k_fold=shuffled_k_fold,
                state_random_k_fold=state_random_k_fold,
                state_random_k_fold_inner=state_random_k_fold_inner,
                loss_function=loss_function,
                per=per,
                scoring=scoring)
        return model_scores

    def nested_cross_validation_output(self, name_column_output,
                                       n_splits=10,
                                       n_splits_inner=10,
                                       dict_kernel_factories=kernel_factories,
                                       list_bounds_sigma_n=list_bounds_sigma_n,
                                       n_restarts_optimizer_outer=10,
                                       n_restarts_optimizer_inner=2,
                                       grouped_k_fold=True,
                                       shuffled_k_fold=True,
                                       state_random_k_fold=0,
                                       state_random_k_fold_inner=1,
                                       loss_function=calculate_negative_log_predictive_probability,
                                       per="per_fold",
                                       scoring="relative_error_original"):
        names = get_data_names(data_path)
        data = self.scaling_method.scale_data(data_path)
        index_input = [i for i, name in enumerate(names) if name not in names_column_output]
        names_input = [names[i] for i in index_input]
        features = data[:, index_input]
        labels = data[:, names.index(name_column_output)]

        # a configuration must never be split across folds
        groups = get_groups(features, names_input) if grouped_k_fold else None
        index_output = names.index(name_column_output)

        list_score, list_sigma, list_selected = [], [], []
        splitter = create_k_fold_splitter(n_splits, grouped_k_fold, shuffled_k_fold,
                                          state_random_k_fold)
        splitter_inner = create_k_fold_splitter(n_splits_inner, grouped_k_fold, shuffled_k_fold,
                                                state_random_k_fold_inner)
        for index_train, index_test in splitter.split(features, labels, groups=groups):
            # with a single candidate there is nothing to select, so the inner folds are skipped
            if len(dict_kernel_factories) * len(list_bounds_sigma_n) == 1:
                name_kernel_optimal, bounds_optimal = next(iter(dict_kernel_factories)), list_bounds_sigma_n[0]
            else:
                # the inner folds pretend that only the training data of this outer fold is known
                groups_inner = groups[index_train] if grouped_k_fold else None
                dict_score_inner = {}
                for name_kernel_inner in dict_kernel_factories.keys():
                    for bounds_inner in list_bounds_sigma_n:
                        list_score_inner = []
                        for index_train_inner, index_test_inner in \
                                splitter_inner.split(features[index_train],
                                                     labels[index_train],
                                                     groups=groups_inner):
                            # the inner indexes address the training part, not the whole data
                            index_fit = index_train[index_train_inner]
                            index_score = index_train[index_test_inner]
                            model_inner = self.fit_model(features[index_fit], labels[index_fit],
                                                         name_kernel_inner, bounds_inner,
                                                         n_restarts_optimizer_inner)
                            mean_inner, sigma_inner = model_inner.predict(features[index_score],
                                                                          return_std=True)
                            loss_inner = loss_function(labels[index_score], mean_inner, sigma_inner)
                            # a lower loss is a higher score
                            list_score_inner.append(-np.mean(loss_inner))
                        dict_score_inner[(name_kernel_inner, bounds_inner)] = np.mean(list_score_inner)

                name_kernel_optimal, bounds_optimal = max(dict_score_inner, key=dict_score_inner.get)
            model = self.fit_model(features[index_train], labels[index_train],
                                   name_kernel_optimal, bounds_optimal,
                                   n_restarts_optimizer_outer)
            mean_predicted, sigma_predicted = model.predict(features[index_test], return_std=True)

            if scoring == "r2_scaled":
                y_true = labels[index_test]
                y_predicted = mean_predicted
            else:
                y_true = np.asarray(self.scaling_method.unscale_output(labels[index_test],
                                                                       data_path, pos=index_output))
                y_predicted = np.asarray(self.scaling_method.unscale_output(mean_predicted,
                                                                            data_path, pos=index_output))

            if per == "per_fold":
                list_score.append(calculate_score(y_true, y_predicted, scoring))
                list_sigma.append(np.mean(sigma_predicted))
            else:
                debug.check(scoring == "relative_error_original", "per_sample needs a score per point.")
                list_score.extend(np.abs(y_predicted - y_true) / np.abs(y_true))
                list_sigma.extend(sigma_predicted)
            list_selected.append((name_kernel_optimal, bounds_optimal))

        debug.info(1, "{0}: {1}-fold {2} {3:.4f} +- {4:.4f}, sigma {5:.4f}".format(
            name_column_output, n_splits, scoring, np.mean(list_score),
            np.std(list_score), np.mean(list_sigma)))
        debug.info(1, "{0}: selected {1}".format(name_column_output, list_selected))
        return np.mean(list_score)

    # override the cross_validation by using nested_cross_validation without an inner loop
    # -> same preprocessing but pre-selected kernel and pre-selected bounds of sigma_n
    # -> less runtime than nested_cross_validation
    def cross_validation(self, test_only=None, n_splits=10, grouped=False, shuffled=False, state_random=0,
                         scoring="r2_scaled"):
        """Scores the Gaussian Process that the .lib path fits, with its preprocessing and ARD kernel."""
        name_kernel = get_name_kernel()
        return self.nested_cross_validation(test_only,
                                            n_splits=n_splits,
                                            dict_kernel_factories={name_kernel: kernel_factories[name_kernel]},
                                            list_bounds_sigma_n=[get_bounds_sigma_n()],
                                            n_restarts_optimizer_outer=n_restarts_optimizer,
                                            grouped_k_fold=grouped,
                                            shuffled_k_fold=shuffled,
                                            state_random_k_fold=state_random,
                                            scoring=scoring)
