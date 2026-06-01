from typing import TypedDict, TypeAlias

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