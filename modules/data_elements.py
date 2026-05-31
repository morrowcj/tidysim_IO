from typing import Any, TypeAlias

BASIC_ELEMENT_EXAMPLE = 98.6
NAMED_ELEMENT_EXAMPLE = {"body_temp": 98.6}
MULTI_ELEMENT_EXAMPLE = {"oral_temp": 98.6, "rectal_temp": 99.1}
DICT_ELEMENT_EXAMPLE = {"body_temp": {"F": 98.6, "C": 37}}
LIST_ELEMENT_EXAMPLE = {"C_F": [98.6, 37]}
CLOBBER_ELEMENT_EXAMPLE = {"value": 102.1, "normal": 98.6}

# Type alias for a valid element dictionary
DataElement: TypeAlias = dict[str, Any]

def format_data_element(*args, **kwargs) -> DataElement:
    if len(args) > 1:
        raise Exception(f"only one unnamed allowed. {len(args)} provided. Use **kwargs instead.")

    bare_name = "value" if "value" not in kwargs else "_value"
    arg_var = {bare_name: args[0]} if args and len(args) == 1 else None
    all_vars = dict(**arg_var, **kwargs) if kwargs and arg_var else arg_var or kwargs

    return all_vars

def timestamp_data_element(timestamp: int, *unnamed, time_name = "_t", **named) -> DataElement:
    variables_dict = format_data_element(*unnamed, **named)
    return dict(**{time_name: timestamp}, **variables_dict)

def element_has_time(element: DataElement, time_name = "_t") -> bool:
    return time_name in element

if __name__ == '__main__':
    # Test format_data_element
    print(format_data_element(BASIC_ELEMENT_EXAMPLE))
    print(format_data_element(**NAMED_ELEMENT_EXAMPLE))
    print(format_data_element(**MULTI_ELEMENT_EXAMPLE))
    print(format_data_element(**DICT_ELEMENT_EXAMPLE))
    print(format_data_element(**LIST_ELEMENT_EXAMPLE))
    print(format_data_element(BASIC_ELEMENT_EXAMPLE, **NAMED_ELEMENT_EXAMPLE))
    print(format_data_element(BASIC_ELEMENT_EXAMPLE, **CLOBBER_ELEMENT_EXAMPLE))

    # test time stamp
    print(timestamp_data_element(1, BASIC_ELEMENT_EXAMPLE))
    print(timestamp_data_element(2, **NAMED_ELEMENT_EXAMPLE))
    print(timestamp_data_element(3, **MULTI_ELEMENT_EXAMPLE))
    print(timestamp_data_element(4, **DICT_ELEMENT_EXAMPLE))
    print(timestamp_data_element(4, **LIST_ELEMENT_EXAMPLE))
    print(timestamp_data_element(5, BASIC_ELEMENT_EXAMPLE, **NAMED_ELEMENT_EXAMPLE))
    print(timestamp_data_element(6, BASIC_ELEMENT_EXAMPLE, **CLOBBER_ELEMENT_EXAMPLE))
