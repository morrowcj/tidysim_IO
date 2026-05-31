from dataclasses import dataclass, field
from typing import TypedDict, Optional, TypeAlias

import pandas as pd

# Type alias for a valid grouping dictionary
GroupingElement: TypeAlias = dict[str, int|str]

def make_group(**kwargs) -> GroupingElement:
    return dict(**kwargs)


class InfoMap(TypedDict):
    module: str
    caller: str
    variable_name: str
    units: str # less memory than enum
    group: dict[str, str | int]


def make_infomap(
        module: str, caller: str, variable_name: str, units: str, **groups
) -> InfoMap:
    return dict(
        module = module,
        caller = caller,
        variable_name = variable_name,
        units = units,
        group = groups or dict() # empty dict if not groups
    )


def get_infomap_address(info_map: dict) -> tuple:
    return tuple([info_map['module'], info_map['caller'], info_map['variable_name']])

@dataclass
class InfoMapCollection:
    addresses = list[tuple]

    def _module_present(self, module: str):
        return module in self.map_dict

    def _caller_present(self, module: str, caller: str):
        return caller in self.map_dict[module]

    def _variable_present(self, module: str, caller: str, variable_name: str):
        return variable_name in self.map_dict[module][caller]

    def add_variable(self):
        pass

    # def append(self, info_map: InfoMap):
    #     self._add_module()
    #     self.info_maps.append(info_map)

if __name__ == '__main__':
    print(make_infomap(
        'Field', 'measure_the_field', 'field_attribute',
        "unitless"
    ))

    print(make_infomap(
        'Field', 'measure_the_field', 'field_attribute',
        "unitless",
        color = "red", shape = "circle"
    ))