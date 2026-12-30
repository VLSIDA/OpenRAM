# See LICENSE for licensing information.
#
# Copyright (c) 2016-2024 Regents of the University of California and The Board
# of Regents for the Oklahoma Agricultural and Mechanical College
# (acting for and on behalf of Oklahoma State University)
# All rights reserved.
#
import os
import csv
import math
import inspect
import numpy as np
from abc import ABC, abstractmethod
from openram import debug


process_transform = {'SS':0.0, 'TT': 0.5, 'FF':1.0}
names_scoring = ("r2_scaled", "r2_original", "relative_error_original") # scores of cross validation (parameter of cross_validation() and nested_cross_validation())

# FIXME - name-keyed data would enable a clean five-part separation:
# 1) data import
# 2) feature selection (dropping constant columns and removing duplicated rows)
# 3) transformation and inverse transformation per column
# 4) normalization of the input
# 5) centering the output (this function would need to return the mean)
# would solve these problems:
# -> positional inputs and outputs with a hardcoded num_inputs = 9 (see FIXME in regression_model.py)
# -> allows unscaling data for standard deviations
# -> no hidden log2 transformation for num_words in minmax-scaling
# -> better cross validation (input normalization only with the help of the training data set)

# num_words has no entry since get_data() and get_lib_values() already log2 it
domain_knowledge_transform = {"word_size": (np.log2, np.exp2),
                              "words_per_row": (np.log2, np.exp2),
                              "local_array_size": (lambda x: np.log2(x + 1), lambda y: np.exp2(y) - 1),
                              "slew": (np.log2, np.exp2),
                              "load": (np.log2, np.exp2),
                              "rise_delay": (np.log2, np.exp2),
                              "fall_delay": (np.log2, np.exp2),
                              "rise_slew": (np.log2, np.exp2),
                              "fall_slew": (np.log2, np.exp2),
                              "write1_power": (np.log2, np.exp2),
                              "write0_power": (np.log2, np.exp2),
                              "read1_power": (np.log2, np.exp2),
                              "read0_power": (np.log2, np.exp2),
                              "leakage_power": (np.log2, np.exp2)}

def get_data_names(file_name, exclude_area=True):
    """
    Returns just the data names in the first row of the CSV
    """

    with open(file_name, newline='') as csvfile:
        csv_reader = csv.reader(csvfile, delimiter=' ', quotechar='|')
        row_iter = 0
        # reader is iterable not a list, probably  a better way to do this
        for row in csv_reader:
            # Return names from first row
            names = row[0].split(',')
            break
    if exclude_area:
        try:
            area_ind = names.index('area')
        except ValueError:
            area_ind = -1

        if area_ind != -1:
            names = names[:area_ind] + names[area_ind+1:]
    return names

def get_data(file_name):
    """
    Returns data in CSV as lists of features
    """

    with open(file_name, newline='') as csvfile:
        csv_reader = csv.reader(csvfile, delimiter=' ', quotechar='|')
        row_iter = 0
        removed_items = 1
        for row in csv_reader:
            row_iter += 1
            if row_iter == 1:
                feature_names = row[0].split(',')
                input_list = [[] for _ in range(len(feature_names)-removed_items)]
                try:
                    # Save to remove area
                    area_ind = feature_names.index('area')
                except ValueError:
                    area_ind = -1

                try:
                    process_ind = feature_names.index('process')
                except:
                    debug.error('Process not included as a feature.')
                continue



            data = []
            split_str = row[0].split(',')
            for i in range(len(split_str)):
                if i == process_ind:
                    data.append(process_transform[split_str[i]])
                elif i == area_ind:
                    continue
                else:
                    data.append(float(split_str[i]))

            data[0] = math.log(data[0], 2)

            for i in range(len(data)):
                input_list[i].append(data[i])

    return input_list

def apply_samples_to_data(all_data, algo_samples):
    # Take samples from algorithm and match them to samples in data
    data_samples, unused_data = [], []
    sample_positions = set()
    for sample in algo_samples:
        sample_positions.add(find_sample_position_with_min_error(all_data, sample))

    for i in range(len(all_data)):
        if i in sample_positions:
            data_samples.append(all_data[i])
        else:
            unused_data.append(all_data[i])

    return data_samples, unused_data

def find_sample_position_with_min_error(data, sampled_vals):
    min_error = 0
    sample_pos = 0
    count = 0
    for data_slice in data:
        error = squared_error(data_slice, sampled_vals)
        if min_error == 0 or error < min_error:
            min_error = error
            sample_pos = count
        count += 1
    return sample_pos

def squared_error(list_a, list_b):
    error_sum = 0;
    for a,b in zip(list_a, list_b):
        error_sum+=(a-b)**2
    return error_sum


def get_max_min_from_datasets(dir):
    if not os.path.isdir(dir):
        debug.warning("Input Directory not found:{}".format(dir))
        return [], [], []

    # Assuming all files are CSV
    data_files = [f for f in os.listdir(dir) if os.path.isfile(os.path.join(dir, f))]
    maxs,mins,sums,total_count = [],[],[],0
    for file in data_files:
        data = get_data(os.path.join(dir, file))
        # Get max, min, sum, and count from every file
        data_max, data_min, data_sum, count = [],[],[], 0
        for feature_list in data:
            data_max.append(max(feature_list))
            data_min.append(min(feature_list))
            data_sum.append(sum(feature_list))
            count = len(feature_list)

        # Aggregate the data
        if not maxs or not mins or not sums:
             maxs,mins,sums,total_count = data_max,data_min,data_sum,count
        else:
            for i in range(len(maxs)):
                maxs[i] = max(data_max[i], maxs[i])
                mins[i] = min(data_min[i], mins[i])
                sums[i] = data_sum[i]+sums[i]
            total_count+=count

    avgs = [s/total_count for s in sums]
    return maxs,mins,avgs

def get_max_min_from_file(path):
    if not os.path.isfile(path):
        debug.warning("Input file not found: {}".format(path))
        return [], [], []


    data = get_data(path)
    # Get max, min, sum, and count from every file
    data_max, data_min, data_sum, count = [],[],[], 0
    for feature_list in data:
        data_max.append(max(feature_list))
        data_min.append(min(feature_list))
        data_sum.append(sum(feature_list))
        count = len(feature_list)

    avgs = [s/count for s in data_sum]
    return data_max, data_min, avgs

def get_data_and_scale(file_name, sample_dir):
    maxs,mins,avgs = get_max_min_from_datasets(sample_dir)

    # Get data
    all_data = get_data(file_name)

    # Scale data from file
    self_scaled_data = [[] for _ in range(len(all_data[0]))]
    self_maxs,self_mins = [],[]
    for feature_list, cur_max, cur_min in zip(all_data,maxs, mins):
        for i in range(len(feature_list)):
            self_scaled_data[i].append((feature_list[i]-cur_min)/(cur_max-cur_min))

    return np.asarray(self_scaled_data)

def rescale_data(data, old_maxs, old_mins, new_maxs, new_mins):
    # unscale from old values, rescale by new values
    data_new_scaling = []
    for data_row in data:
        scaled_row = []
        for val, old_max,old_min, cur_max, cur_min in zip(data_row, old_maxs,old_mins, new_maxs, new_mins):
            unscaled_data = val*(old_max-old_min) + old_min
            scaled_row.append((unscaled_data-cur_min)/(cur_max-cur_min))

        data_new_scaling.append(scaled_row)

    return data_new_scaling

def sample_from_file(num_samples, file_name, sample_dir=None):
    """
    Get a portion of the data from CSV file and scale it based on max/min of dataset.
    Duplicate samples are trimmed.
    """

    if sample_dir:
        maxs,mins,avgs = get_max_min_from_datasets(sample_dir)
    else:
        maxs,mins,avgs = [], [], []

    # Get data
    all_data = get_data(file_name)

    # Get algorithms sample points, assuming hypercube for now
    num_labels = 1
    inp_dims = len(all_data) - num_labels
    samples = np.random.rand(num_samples, inp_dims)


    # Scale data from file
    self_scaled_data = [[] for _ in range(len(all_data[0]))]
    self_maxs,self_mins = [],[]
    for feature_list in all_data:
        max_val = max(feature_list)
        self_maxs.append(max_val)
        min_val = min(feature_list)
        self_mins.append(min_val)
        for i in range(len(feature_list)):
            self_scaled_data[i].append((feature_list[i]-min_val)/(max_val-min_val))
    # Apply algorithm sampling points to available data
    sampled_data, unused_data = apply_samples_to_data(self_scaled_data,samples)

    #unscale values and rescale using all available data (both sampled and unused points rescaled)
    if len(maxs)!=0 and len(mins)!=0:
        sampled_data = rescale_data(sampled_data, self_maxs,self_mins, maxs, mins)
        unused_new_scaling = rescale_data(unused_data, self_maxs,self_mins, maxs, mins)

    return np.asarray(sampled_data), np.asarray(unused_new_scaling)

def get_scaled_data(file_name):
    """Get data from CSV file and scale it based on max/min of dataset"""

    if file_name:
        maxs,mins,avgs = get_max_min_from_file(file_name)
    else:
        maxs,mins,avgs = [], [], []

    # Get data
    all_data = get_data(file_name)

    # Data is scaled by max/min and data format is changed to points vs feature lists
    self_scaled_data = scale_data_and_transform(all_data)
    data_np = np.asarray(self_scaled_data)
    return data_np

def scale_data_and_transform(data):
    """
    Assume data is a list of features, change to a list of points and max/min scale
    """

    scaled_data = [[] for _ in range(len(data[0]))]
    for feature_list in data:
        max_val = max(feature_list)
        min_val = min(feature_list)

        for i in range(len(feature_list)):
            if max_val == min_val:
                scaled_data[i].append(0.0)
            else:
                scaled_data[i].append((feature_list[i]-min_val)/(max_val-min_val))
    return scaled_data

def scale_input_datapoint(point, file_path):
    """
    Input data has no output and needs to be scaled like the model inputs during
    training.
    """
    maxs, mins, avgs = get_max_min_from_file(file_path)
    debug.info(3, "maxs={}".format(maxs))
    debug.info(3, "mins={}".format(mins))
    debug.info(3, "point={}".format(point))

    scaled_point = []
    for feature, mx, mn in zip(point, maxs, mins):
        if mx == mn:
            scaled_point.append(0.0)
        else:
            scaled_point.append((feature-mn)/(mx-mn))
    return scaled_point

def unscale_data(data, file_path, pos=None):
    if file_path:
        maxs,mins,avgs = get_max_min_from_file(file_path)
    else:
        debug.error("Must provide reference data to unscale")
        return None

    # Hard coded to only convert the last max/min (i.e. the label of the data)
    if pos == None:
        maxs,mins,avgs = maxs[-1],mins[-1],avgs[-1]
    else:
        maxs,mins,avgs = maxs[pos],mins[pos],avgs[pos]
    unscaled_data = []
    for data_row in data:
        unscaled_val = data_row*(maxs-mins) + mins
        unscaled_data.append(unscaled_val)

    return unscaled_data

class data_scaling(ABC):
    """Interface for the scaling applied to the data of a regression model."""
    @abstractmethod
    def scale_data(self, file_path):
        return None

    @abstractmethod
    def scale_input(self, point, file_path):
        return None

    @abstractmethod
    def unscale_output(self, data, file_path, pos=None):
        return None


class minmax_scaling(data_scaling):
    """Scales every feature to [0, 1] using the max/min of the data set."""
    def scale_data(self, file_path):
        return get_scaled_data(file_path)

    def scale_input(self, point, file_path):
        return scale_input_datapoint(point, file_path)

    def unscale_output(self, data, file_path, pos=None):
        return unscale_data(data, file_path, pos=pos)


class no_scaling(data_scaling):
    """Passes the data through unchanged for a model that scales it itself."""
    def scale_data(self, file_path):
        return np.asarray(get_data(file_path)).transpose()

    def scale_input(self, point, file_path):
        return point

    def unscale_output(self, data, file_path, pos=None):
        return data


class domain_knowledge_scaling(data_scaling):
    """Transforms every column that spans powers of two into the log2 space."""
    def get_transform(self, name):
        """Returns the transform and its inverse, the identity for an unlisted column."""
        return domain_knowledge_transform.get(name, (lambda value: value, lambda value: value))

    def scale_data(self, file_path):
        names = get_data_names(file_path)
        scaled_data = []
        for name, feature_list in zip(names, get_data(file_path)):
            transform, _ = self.get_transform(name)
            scaled_data.append(transform(np.asarray(feature_list)))
        return np.asarray(scaled_data).transpose()

    def scale_input(self, point, file_path):
        names = get_data_names(file_path)
        scaled_point = []
        for name, feature in zip(names, point):
            transform, _ = self.get_transform(name)
            scaled_point.append(transform(feature))
        return scaled_point

    def unscale_output(self, data, file_path, pos=None):
        names = get_data_names(file_path)
        if pos is None:
            pos = len(names) - 1
        _, inverse_transform = self.get_transform(names[pos])
        return [inverse_transform(value) for value in data]

def calculate_score(y_true, y_predicted, scoring):
    """Returns the coefficient of determination or the mean relative error of the predictions."""
    debug.check(scoring in names_scoring, "Unknown scoring {0}, use one of {1}.".format(scoring, names_scoring))
    if scoring == "relative_error_original":
        return np.mean(np.abs(y_predicted - y_true) / np.abs(y_true))
    return 1 - np.sum((y_true - y_predicted)**2) / np.sum((y_true - np.mean(y_true))**2)


# TODO - remove the unshuffled fallback once the scikit-learn floor in requirements.txt is 1.6
def supports_shuffled_group_k_fold():
    """Returns whether GroupKFold can shuffle, which scikit-learn added in 1.6."""
    from sklearn.model_selection import GroupKFold
    return "shuffle" in inspect.signature(GroupKFold).parameters


def create_k_fold_splitter(n_splits, grouped=True, shuffled=False, state_random=0):
    """Returns a k-fold splitter that keeps every group within one fold when grouped."""
    from sklearn.model_selection import GroupKFold, KFold
    if not grouped:
        return KFold(n_splits=n_splits,
                     shuffle=shuffled,
                     random_state=state_random if shuffled else None)
    if not shuffled:
        return GroupKFold(n_splits=n_splits)
    if not supports_shuffled_group_k_fold():
        import sklearn
        debug.warning("scikit-learn {0} cannot shuffle a GroupKFold, so an unshuffled one is "
                      "used. Raise the scikit-learn floor in requirements.txt to 1.6 to shuffle "
                      "the groups.".format(sklearn.__version__))
        return GroupKFold(n_splits=n_splits)
    return GroupKFold(n_splits=n_splits, shuffle=True, random_state=state_random)


def get_groups(features, names_input, names_column_in_no_group=("slew", "load")):
    """Returns one group index per row, where a group is one SRAM configuration."""
    index_config = [i for i, name in enumerate(names_input) if name not in names_column_in_no_group]
    _, array_group = np.unique(features[:, index_config], axis=0, return_inverse=True)
    return array_group.ravel() # ravel() flattens the array -> 1D array

def abs_error(labels, preds):
    total_error = 0
    for label_i, pred_i in zip(labels, preds):
        cur_error = abs(label_i[0]-pred_i[0])/label_i[0]
        total_error += cur_error
    return total_error/len(labels)

def max_error(labels, preds):
    mx_error = 0
    for label_i, pred_i in zip(labels, preds):
        cur_error = abs(label_i[0]-pred_i[0])/label_i[0]
        mx_error = max(cur_error, mx_error)
    return mx_error

def min_error(labels, preds):
    mn_error = 1
    for label_i, pred_i in zip(labels, preds):
        cur_error = abs(label_i[0]-pred_i[0])/label_i[0]
        mn_error = min(cur_error, mn_error)
    return mn_error
