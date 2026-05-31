from copy import deepcopy
from dataclasses import dataclass, field
from typing import TypeAlias, Dict, TypedDict
import pandas as pd

# local imports
from helper_functions import repeat_df_rows
from modules.data_elements import DataElement
from modules.data_elements import element_has_time, timestamp_data_element
from modules.info_map import GroupingElement, make_group

_TIME_NAME = "_t"

class CompactVarDict(TypedDict):
    variable: str
    data: list[list[DataElement]]
    groups: list[GroupingElement]

@dataclass
class CompactVariable:
    variable: str
    data: list[list[DataElement]] = field(default_factory=list)
    groups: list[GroupingElement] = field(default_factory=list)

    def __post_init__(self):
        # handle explicit Nones
        if self.data is None:
            self.data = []
        if self.groups is None:
            self.groups = []

        # handle one data list given without a group
        if len(self.data) == 1 and len(self.groups) < 1:
            self.groups.append({})

        # handle groups given without data by making an empty list for each grouping element
        if self.groups is len(self.groups) > 0 and len(self.data) == 0:
            self.data = [[]] * len(self.groups)

        # raise an exception if we can't fix it
        if not self._is_valid:
            raise Exception("invalid specification: data and groups must be the same length")

    @property
    def n_groups(self):
        return len(self.groups)

    @property
    def _dimensions_conform(self):
        return len(self.data) == len(self.groups)

    @property
    def _is_valid(self):
        meta_present = self.groups is not None
        data_present = self.data is not None
        return all([meta_present, data_present, self._dimensions_conform])

    @property
    def group_df(self):
        group_df = pd.DataFrame(self.groups)
        return group_df if not group_df.empty else None

    def is_group_present(self, group: dict):
        return group in self.groups

    def add_group(self, group: dict):
        has_group = self.is_group_present(group)

        if not has_group:
            self.groups.append(group)
            self.data.append([])

    def append(self, t: int, *unnamed, group: GroupingElement | None = None, **named):
        element = timestamp_data_element(t, time_name = _TIME_NAME, *unnamed, **named)

        if not element_has_time(element):
            raise ValueError("data element does not have a time stamp")

        group = group or {} # empty group if None

        self.add_group(group)
        group_index = [i for i, v in enumerate(self.groups) if v == group][0]

        self.data[group_index].append(element)

    def to_dict(self) -> dict:
        return self.__dict__

    @classmethod
    def from_dict(cls, data: CompactVarDict) -> CompactVariable:
        return cls(variable = d["variable"], data = d["data"], groups = d["groups"])

    def tidy_data_long(self) -> pd.DataFrame:
        if not self._is_valid:
            raise Exception("can't get data frame because spec is invalid")

        data_dfs = [pd.DataFrame(dt) for dt in self.data]
        group_dfs = [pd.DataFrame([grp], dtype = "category") for grp in self.groups]
        group_dfs = [
            repeat_df_rows(grp, n=df.shape[0]) if df.shape[0] > 0 else grp for grp, df in zip(group_dfs, data_dfs)
        ]
        joined_dfs = [
            pd.concat([grp, dat], axis=1) if grp.shape[0] > 0 else dat for grp, dat in zip(group_dfs, data_dfs)
        ]
        combined_df = pd.concat(joined_dfs).reset_index(drop=True)

        return combined_df

    def tidy_data_wide(self) -> pd.DataFrame | None:
        if self.group_df is None:
            Warning("can't make a wide table, because no grouping variables exist. Try tidy_data_long")
            return None

        df = self.tidy_data_long()

        time_col = _TIME_NAME

        if not time_col in df.columns:
            Warning("No time column is available, cannot make a wide table. Try tidy_data_long")
            return None

        group_names = self.group_df.columns.to_list()

        return df.pivot(index=time_col, columns=group_names)


def unpack_internal_compacts(source: dict, target: dict, inplace=False) -> dict | None:
    target_copy = deepcopy(target)

    for k, v in source.items():
        if isinstance(v, dict):
            unpack_internal_compacts(v, target_copy.setdefault(k, {}), True)
        elif isinstance(v, CompactVariable):
            target_copy[k] = v.__dict__
        else:
            target_copy[k] = v

    if inplace:
        target.update(target_copy)
        return None

    return target_copy

# Custom Typing
CallerGroup: TypeAlias = Dict[str, CompactVariable]
ModuleGroup: TypeAlias = Dict[str, CallerGroup]
PoolGroup: TypeAlias = Dict[str, ModuleGroup]

if __name__ == '__main__':
    # Test the main functionality

    # single variable
    x = CompactVariable("width")
    x.append(0, 12)
    x.append(1, 13)
    x.append(2, 14)
    x.append(3, 11)
    x.tidy_data_long()

    # syntax testing
    x.append(0, 12, group = dict(color = "pink"))
    x.append(0, group = dict(color = "pink"), second_width = 15)
    print(x.group_df)
    x.tidy_data_long()

    # multiple variables
    y = CompactVariable("measurements")
    y.append(0, width = 14)
    y.append(1, width = 12, height = 5)
    y.append(2, width = 13, height = 3)
    y.append(3, height = 1)
    print(y.tidy_data_long())
    print(y.to_dict())

    # with groups
    z = CompactVariable("measurements")
    ## red squares
    red_square_group: GroupingElement = make_group(shape ="square", color ="red")
    z.append(0, width = 14, height = 12, group = red_square_group)
    z.append(1, width = 10, height = 9, group = red_square_group)
    z.append(2, width = 13, height = 10, group = red_square_group)
    ## blue squares
    blue_square_group: GroupingElement = make_group(shape ="square", color ="blue")
    z.append(0, width = 10, height = 10, group = blue_square_group)
    z.append(1, width = 14, height = 12, group = blue_square_group)
    z.append(2, width = 17, height = 5, group = blue_square_group)
    ## red circles
    red_circle_group: GroupingElement = make_group(shape ="circle", color ="red")
    z.append(0, width = 10, height = 9, group = red_circle_group)
    z.append(1, width = 10, height = 5, group = red_circle_group)
    z.append(2, width = 12, height = 12, group = red_circle_group)
    print(z.tidy_data_long())
    print(z.tidy_data_wide())