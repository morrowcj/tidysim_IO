import sys

import numpy as np

sys.path.append("modules")

from output_pool import CompactOutputPool

class ToySimulator:
    def __init__(self):
        self.cvp = CompactOutputPool()

    def simulate(self, n_time: int = 100):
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
                    has_ants=True if fld == 1 or lyr == 0 else False,
                )

                # add some contextual components
                if lyr == 0 and t % 3 == 0:
                    data["value"] = "${0}".format(str(round(1000 + 100 * t * np.random.random(), 2)))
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