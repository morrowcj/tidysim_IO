import random
from copy import deepcopy
from dataclasses import dataclass, field
from typing import Dict, TypeAlias

import numpy as np
import pandas
import pandas as pd

"""
1. create the group for a variable, by combining its module, caller, and variable name, plus any other groupings
2. check if the module.caller.variable combination already exists
  a. if it doesn't exist, add it
  b. if it does exist, check if the sub group exists (other groupings) 
    i. if it does exist, append the value and the time to the list for that sub-group
    ii. if not, add the grouping and insert the value and time.
"""


def main():
    simmer = ToySimulator()
    simmer.sumulate()

    return simmer.cvp.pool


class ToySimulator:
    def __init__(self):
        self.cvp = CompactVariablePool()

    def sumulate(self, n_time: int = 100):
        for t in range(n_time):
            self.measure_single_vars(t)
            self.measure_multiple_vars(t)
            # TODO: Do some stuff before the nested vars (save a snapshot for manipulation

            self.measure_nested_vars(t)

    def measure_single_vars(self, t):
        for fld in range(5):
            for var in range(10):
                for crp in ["corn", "alfalfa"]:
                    # daily vars
                    group = dict(field = f"field_{fld}", crop = crp)
                    x = (var / 2) ** np.abs(np.random.normal() * t)
                    var_name = f"variable_number_{var}"
                    self.cvp.add_variable(t, "FieldManager", "measure_field_variable", var_name, group=group, value = x)
                    # periodic vars
                    periodic_i = 0
                    if t % 10 == 0:
                        periodic_name = f"periodic_variable_{var}"
                        y = 0.25 * t + np.random.random()
                        self.cvp.add_variable(
                            t, "FieldManager", "measure_field_variable", periodic_name, group=group, value = y
                        )
                        periodic_i += 1

    def measure_multiple_vars(self, t):
        for fld in range(5):
            for lyr in range(3):
                # dictionary of grouped data, measured daily
                group = dict(field=f"field_{fld}", soil_layer=lyr)
                data = dict(
                    water_content=0.2 + (0.01 * lyr) + np.random.normal(scale=0.1),
                    phosphorus=.8 + np.random.normal(scale=0.2),
                    nitrogen=.5 + np.random.normal(scale=0.2),
                    has_ants=True if field == 1 or lyr == 0 else False,
                )

                # add some contextual components
                if lyr == 0 and t % 3 == 0:
                    data["value"] = "$" + str(round(1000 + 100 * t * np.random.random(), 2))
                    group["herd"] = fld

                self.cvp.add_variable(
                    t, "SoilModule", "collect_soil_vars", "soil_variables", group=group, **data
                )

    def measure_nested_vars(self, t):
        lst = [t * x for x in [1, 2, 3]]
        self.cvp.add_variable(
            t, "NestedMod", "nest_some_data", "nested_vars", group=dict(nest_grp="list"),
            nested_data=lst
        )
        tpl = ((t / x) if x > 0 else 0 for x in [1, 2, 3])
        self.cvp.add_variable(
            t, "NestedMod", "nest_some_data", "nested_vars", group=dict(nest_grp="tuple"),
            nested_data=tpl
        )
        dct = {"x" + str(x): x + t for x in [1, 2, 3]}
        self.cvp.add_variable(
            t, "NestedMod", "nest_some_data", "nested_vars", group=dict(nest_grp="dict"),
            nested_data=dct
        )


@dataclass
class CompactVariable:
    data: list[list] = field(default_factory=list)
    groups: list[dict] = field(default_factory=list)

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
        joined_dfs = [
            pd.concat([grp, dat], axis=1) if grp.shape[0] > 0 else dat for grp, dat in zip(group_dfs, data_dfs)
        ]
        combined_df = pd.concat(joined_dfs)

        return combined_df

    def tidy_data_wide(self) -> pd.DataFrame:
        df = self.tidy_data_long()
        group_names = self._group_tab.columns.to_list()

        return df.pivot(index="_t", columns=group_names)


# ---- Custom Typing ----
CallerGroup: TypeAlias = Dict[str, CompactVariable]
ModuleGroup: TypeAlias = Dict[str, CallerGroup]
PoolGroup: TypeAlias = Dict[str, ModuleGroup]

# Data Organized by hierarchy
EXAMPLE_POOL_STRUCT = {
    "Module_1": {
        "Caller_1": {
            "var_1": CompactVariable(),
            "var_2": CompactVariable(),
        },
        "Caller_2": {
            "var_3": CompactVariable(),
            "var_4": CompactVariable(),
        }
    },
    "Module_2": {
        "Caller_3": {
            "var5": CompactVariable()
        }
    }
}


class CompactVariablePool:
    def __init__(self, pool: PoolGroup | None = None):
        self.pool: PoolGroup | dict = pool if pool is not None else {}

    def add_module(self, module: str):
        if not module in self.pool:
            self.pool[module] = {}

    def add_caller(self, module: str, caller: str):
        self.add_module(module)
        if not caller in self.pool[module]:
            self.pool[module][caller] = {}
        pass

    def add_variable(self, _t: int, module: str, caller: str, name: str, group: dict | None = None, **values):
        self.add_caller(module, caller)
        if not name in self.pool[module][caller]:
            self.pool[module][caller][name] = CompactVariable()

        if values:
            value_dict = timestamp_data(_t, **values)
        else:
            raise ValueError("missing values arguments (**values)")

        group = group if group is not None else {}

        self.pool[module][caller][name].append(value_dict, group)

    def _to_dict(self) -> dict:
        return unpack_compact_variables(self.pool, {}, False)


## ---- Standalone Functions ----

def df_rep(df: pd.DataFrame, n: int) -> pd.DataFrame:
    index_rep = df.index.repeat(n)
    return df.loc[index_rep].reset_index(drop=True)


def timestamp_data(time: int, **variables) -> dict:
    return dict(_t=time, **variables)


def unpack_compact_variables(source: dict, target: dict, inplace=False) -> dict | None:
    target_copy = deepcopy(target)

    for k, v in source.items():
        if isinstance(v, dict):
            unpack_compact_variables(v, target_copy.setdefault(k, {}), True)
        elif isinstance(v, CompactVariable):
            target_copy[k] = v.__dict__
        else:
            target_copy[k] = v

    if inplace:
        target.update(target_copy)
        return None

    return target_copy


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
    x = CompactVariable()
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
        groups=tmp["sub_group_keys"], data=tmp["data"]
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

    a = timestamp_data(100, x=[1, 4, 5], y="fish", z={"a": "apple", "b": "banana"})
    b = timestamp_data(120, x=[2, 8, 10], y="bird", z={"c": "cheese", "d": "danish"})
    l = [a, b]
    dd = pd.DataFrame(l)
    print(dd)

    dd.explode("x")

    dd.assign(
        **pd.json_normalize(dd["z"], record_prefix="z.")
    )  # .assign(
    #     **pd.json_normalize(dd["x"])
    # )

    ## Test adding to pool

    pool_obj = CompactVariablePool()
    pool_obj.add_variable(100, "mod", "call", "var1", x=10, y=20)
    print(pool_obj.pool)

    pool_obj.pool["mod"]["call"]["var1"].tidy_data_long()

    print(pool_obj._to_dict())

    zz = CompactVariablePool(EXAMPLE_POOL_STRUCT)
    pprint.pprint(zz._to_dict())
