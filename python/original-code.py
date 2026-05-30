from dataclasses import dataclass, field
from typing import Dict

import numpy as np
import pandas as pd

"""
1. create the group for a variable, by combining its module, caller, and variable name, plus any other groupings
2. check if the module.caller.variable combination already exists
  a. if it doesn't exist, add it
  b. if it does exist, check if the sub group exists (other groupings) 
    i. if it does exist, append the value and the time to the list for that sub-group
    ii. if not, add the grouping and insert the value and time.
"""

# @dataclass
# class CompactVariablePool:
#     pool: Dict[str, ModuleGroup]

# @dataclass
# class ModuleGroup:
#     module: str
#     callers_data: Dict[str, VariablesGroup]

# @dataclass
# class VariableGroup:
#     module: str
#     caller: str
#     variables_data: Dict[str, CompactVariable]

@dataclass
class CompactVariable:
    variable: str
    groups: list[dict] = field(default_factory=list)
    data: list[list] = field(default_factory=list)

    def __post_init__(self):
        # try to fix dimensions from groups given without data
        if len(self.groups) > 0 and len(self.data) == 0:
            self.data = [[]] * len(self.groups)
        # raise an exception if we can't fix it
        if not self._is_valid:
            raise Exception("invalid specification")

    @property
    def n_groups(self):
        return len(self.groups)

    @property
    def _is_valid(self):
        meta_present = self.groups is not None
        data_present = self.data is not None
        equal_lengths = len(self.groups) == len(self.data)
        return all([meta_present, data_present, equal_lengths])

    @property
    def _group_tab(self):
        return pd.DataFrame(self.groups)

    def is_group_present(self, group: dict):
        return group in self.groups

    def element_has_timestamp(self, element: dict):
        return "_t" in element

    def append(self, element: dict, group: dict):
        self.add_group(group)
        group_index = [i for i, v in enumerate(self.groups) if v == group][0]

        if not self.element_has_timestamp(element):
            raise Warning("element does not have a time stamp")

        self.data[group_index].append(element)

    def add_group(self, group: dict):
        has_group = self.is_group_present(group)

        if not has_group:
            self.groups.append(group)
            self.data.append([])

    def tidy_data_long(self) -> pd.DataFrame:
        if not self._is_valid:
            raise Exception("can't get data frame because spec is invalid")

        data_dfs = [pd.DataFrame(dt) for dt in self.data]
        group_dfs = [pd.DataFrame([grp]) for grp in self.groups]
        group_dfs = [df_rep(grp, n=df.shape[0]) if df.shape[0] > 0 else grp for grp, df in zip(group_dfs, data_dfs)]
        joined_dfs = [pd.concat([grp, dat], axis=1) for grp, dat in zip(group_dfs, data_dfs)]
        combined_df = pd.concat(joined_dfs)

        return combined_df

    def tidy_data_wide(self) -> pd.DataFrame:
        df = self.tidy_data_long()
        group_names = self._group_tab.columns.to_list()

        return df.pivot(index="_t", columns=group_names)

## ---- Standalone Functions ----

def df_rep(df: pd.DataFrame, n: int) -> pd.DataFrame:
    index_rep = df.index.repeat(n)
    return df.loc[index_rep].reset_index(drop=True)

def timestamp_data(time: int, **variables) -> dict:
    return dict(_t=time, **variables)
# TODO: need to ensure that data are time stamped.


if __name__ == '__main__':

    ## Alternative structure - all data elements have simday (t) embedded
    tmp = {
        "group_key": {"module": "Field", "caller": "get_yield"},
        "sub_group_keys": [
            {"field": 1, "crop": "corn"},
            {"field": 1, "crop": "alfalfa"},
            {"field": 1, "crop": "alfalfa", "soil_layer": 1},
        ],
        "data": [
            [{"_t": 1, "x": 1}, {"_t": 5, "x": 2}, {"_t": 10, "x": 3}, {"_t": 11, "x": 4}, {"_t": 12, "x": 5}],
            [{"_t": 5, "x": 3}, {"_t": 6, "x": 3, "y": 7.1}, {"_t": 7, "x": 3, "y": 7.2}],
            [],
        ]
    }

    ## Test appending
    x = CompactVariable("var")
    x._is_valid
    x.__dict__
    x.append({"_t": 1, "x": 15.3}, {"color": "blue", "shape": "square"})
    x.__dict__
    x.append({"_t": 15, "x": 22, "y": 12}, {"color": "blue", "shape": "square"})
    x.append({"_t": 15, "x": 11}, {"color": "red", "shape": "triangle"})
    x.append({"_t": 20, "x": 11, "y": 12, "z": "text-value"}, {"color": "red", "shape": "triangle"})
    x.__dict__

    ## Test the original tmp data structure
    y = CompactVariable(
        variable="variable", groups=tmp["sub_group_keys"], data=tmp["data"]
    )
    y.append(dict(_t=10, x=100, y=100, z=100), dict(field=2, crop="corn", soil_layer=1))
    y.__dict__

    dfl = y.tidy_data_long()
    dfw = y.tidy_data_wide()

    print(dfl)
    print("")
    print(dfw)

## EXCELENT!!

"""
TODO: Next steps:
1. join multiple CompactVariables by common keys (t and possibly others)
2. construct the Pool class and the methods for grouping CompactVariables by module, caller, and variable
    a. probably don't need module, caller,  
"""

## Other things

a = timestamp_data(100, x = [1, 4, 5], y = "fish", z = {"a": "apple", "b": "banana"})
b = timestamp_data(120, x = [2, 8, 10], y = "bird", z = {"c": "cheese", "d": "danish"})
l = [a, b]
dd = pd.DataFrame(l)
print(dd)

dd.explode("x")