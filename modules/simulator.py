from modules.info_map import InfoMap, make_infomap
from modules.time_series_records import TimeSeriesRecords

import pandas as pd
import numpy as np


class Simulator:
    def __init__(self):
        self.data_pool: TimeSeriesRecords = TimeSeriesRecords()

    def clear(self):
        self.data_pool = TimeSeriesRecords()

    def simulate(self, n_time: int = 100, sim_singles: bool = True, sim_subkey: bool = True, sim_nested: bool = True):
        for t in range(n_time):

            if sim_singles:
                self.record_single_variables(t)
            if sim_subkey:
                self.record_subkey_variables(t)
            if sim_nested:
                self.record_nested_variables(t)

    def record_single_variables(self, time: int) -> None:
        address_list = zip(
            ["FieldManager", "FieldManager", "HarvestManager"],  # module
            ["measure_field", "measure_crop", "measure_harvest"]  # caller
        )
        for module, caller in address_list:
            for field in [f"field_{i}" for i in range(5)]:
                for variable in ["x", "y", "z"]:
                    for crop in ["alfalfa", "corn"]:

                        info_map = make_infomap(
                            module, caller, variable, "cm",
                            field=field, crop=crop
                        )

                        # measure a few variables only periodically
                        if variable in [f"var_{n}" for n in [8, 9]] and time % 2 != 0:
                            continue

                        x = 0.25 * time + np.random.normal(scale=3)

                        self.data_pool.append_by_map(t=time, info_map=info_map, value=x)

    def record_subkey_variables(self, time: int) -> None:

        for field in [f"field_{i}" for i in range(2)]:
            for soil_layer in range(3):
                info_map = make_infomap(
                    "Soil", "measure_soil_attributes", "soil_nutrients",
                    "kg/ha",  # probably need way to handle multiple units in production environ.
                    field=field, soil_layer=soil_layer
                )

                self.data_pool.append_by_map(
                    time, info_map,
                    carbon=0.8 + np.random.normal(scale=0.2),
                    nitrogen=0.3 + np.random.normal(scale=0.1),
                    phosphorus=0.02 + np.random.normal(scale=0.05),
                )

    def record_nested_variables(self, time: int) -> None:

        self.data_pool.append_by_map(
            time,
            make_infomap("NestedData", "record_nested_data", "nested_list", "unitless"),
            [time * x for x in [1, 2, 3]]
        )

        self.data_pool.append_by_map(
            time,
            make_infomap("NestedData", "record_nested_data", "nested_tuple", "unitless"),
            ((time / x) if x > 0 else 0 for x in [1, 2, 3])
        )

        self.data_pool.append_by_map(
            time,
            make_infomap("NestedData", "record_nested_data", "nested_dict", "unitless"),
            {"x" + str(x): x + time for x in [1, 2, 3]}
        )

if __name__ == '__main__':
    sim_machine = Simulator()
    sim_machine.simulate(8)

    print(pd.DataFrame(sim_machine.data_pool.records).head())

    dfl = sim_machine.data_pool.tidy_data_long()
    dfw = sim_machine.data_pool.tidy_data_wide()

    print(dfl[["time", "field", "crop", "value"]])

    dfl.loc[("FieldManager", "measure_field", "x"), ["time", "field", "crop", "value"]]

    # value is an object type, so values for variable "x" still are treated as numeric even though complex
    # data types are present elsewhere
    dfl.loc[("FieldManager", "measure_field", "x"), "value"].reset_index(drop = True) < 1
