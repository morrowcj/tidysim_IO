from copy import deepcopy
from dataclasses import dataclass, field

from compact_variable import PoolGroup, CompactVariable, CallerGroup
from modules.data_elements import timestamp_data_element
from modules.info_map import make_group


# # Data Organized by hierarchy
# EXAMPLE_POOL_STRUCT = {
#     "Module_1": {
#         "Caller_1": {
#             "var_1": CompactVariable(),
#             "var_2": CompactVariable(),
#         },
#         "Caller_2": {
#             "var_3": CompactVariable(),
#             "var_4": CompactVariable(),
#         }
#     },
#     "Module_2": {
#         "Caller_3": {
#             "var5": CompactVariable()
#         }
#     }
# }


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

@dataclass
class CompactCallerGroup:
    caller: str
    data: dict = field(default_factory=dict)

    def add_variable_key(self, key: str):
        if not key in self.data.keys():
            self.data[key] = {}

    def add_variable(self, variable: CompactVariable):
        variable_name = variable.variable
        self.add_variable_key(variable_name)
        self.data[variable_name] = variable

    # TODO: dictionary methods
    def to_dict(self) -> dict:
        pass

    @classmethod
    def from_dict(cls, data: dict):
        pass

    # TODO: data frame methods
    def tidy_data_long(self):
        pass

    def tidy_data_wide(self):
        pass


class CompactModuleGroup:
    module: str
    data: dict = field(default_factory=dict)


class CompactOutputPool:
    def __init__(self, pool: PoolGroup | None = None):
        self.pool: PoolGroup | dict = pool if pool is not None else {}

    def add_module(self, module: str):
        if not module in self.pool:
            self.pool[module] = {}

    def add_caller(self, module: str, caller: str):
        self.add_module(module)
        if not caller in self.pool[module]:
            self.pool[module][caller] = {}

    def add_variable(self, _t: int, module: str, caller: str, name: str, group: dict | None = None, **values):
       # TODO: update syntax
        self.add_caller(module, caller)
        if not name in self.pool[module][caller]:
            self.pool[module][caller][name] = CompactVariable(name)

        if values:
            value_dict = timestamp_data_element(_t, **values)
        else:
            raise ValueError("missing values arguments (**values)")

        group = group if group is not None else {}

        self.pool[module][caller][name].append(value_dict, group)

    def to_dict(self) -> dict | None:
        return unpack_internal_compacts(self.pool, {}, False)

if __name__ == '__main__':
    # Test the main functionality
    group = make_group(group = "A")
    x = CompactVariable("x")
    y = CompactVariable("y")
    for i in range(10):
        x.append(i, i*2, group = group)
        y.append(i, i**2, group = group)

    x.to_dict()
