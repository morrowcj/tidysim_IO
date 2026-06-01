from dataclasses import dataclass, field

import pandas as pd

from modules.data_elements import format_data_element
from modules.info_map import InfoMap, make_infomap


class TSRecord(
    # TypedDict, closed=False # part of [PEP 728](https://peps.python.org/pep-0728/)
):
    """
    Dictionary representing a single record (i.e., an individual observation) from a time series.

    The following keys are required:
        module: name of the module
        caller: name of the calling method
        name: name of the variable being recorded

    Any additional keys are the data recorded by the measurement and they each
    represent a property of the observation. These can be measured attributes (e.g., ``height = 13.5``)
    or grouping/meta variables (e.g., ``color = "red", units = "cm"``)

    ``module``, ``caller``, and ``name`` collectively represent
    the "address" of the record, which is important for working with multiple
    records.
    """
    module: str
    caller: str
    variable_name: str
    time: int # for example, any time stamp would work

def map_ts_record(t: int, info_map: InfoMap, *unnamed_measurement, **named_measurements) -> TSRecord:
    measurements = format_data_element(*unnamed_measurement, **named_measurements)
    groupings = format_data_element(units = info_map["units"], **info_map["group"])
    data = measurements | groupings # dictionary merge

    out = dict(
        module = info_map["module"],
        caller = info_map["caller"],
        variable_name = info_map["variable_name"],
        time = t,
        **data
    )

    return out # possible type checker warning here

@dataclass
class TimeSeriesRecords:
    grouping_vars: list = field(default_factory=list) # a pd.Series(..., dtype = "category") may be more efficient
    records: list[TSRecord] = field(default_factory=list)
    _data_frame: pd.DataFrame | None = None

    @property
    def data_frame(self) -> pd.DataFrame:
        if self._data_frame is None:
            return self.tidy_data_long()
        else:
            return self._data_frame

    def _append_grouping_var(self, grouping: str) -> None:
        if grouping not in self.grouping_vars:
            self.grouping_vars.append(grouping)

    def _append_record(self, record: TSRecord) -> None:
        self.records.append(record)

    def append_by_map(self, t: int, info_map: InfoMap, *unnamed_measurement, **named_measurements) -> None:
        record = map_ts_record(t, info_map, *unnamed_measurement, **named_measurements)

        for g in info_map["group"].keys():
            self._append_grouping_var(g)

        self._append_record(record)

    def tidy_data_addressed(self):
        df = (pd.DataFrame(self.records))
        df.reset_index(
            inplace=True, drop=False, names="record_number"
        )
        df.set_index(["module", "caller", "variable_name"], drop=True, inplace=True)

        return df


    def tidy_data_long(
            self,
            index_by_address: bool = True,
            categorize_groups: bool = True,
            categorize_time: bool = True,
            sort: bool = True,
            store: bool = False
    ) -> pd.DataFrame:

        if index_by_address:
            df = self.tidy_data_addressed()
        else:
            df = pd.DataFrame(self.records)

        # convert grouping variables to categorical (highly memory efficient when there are many more observations than
        ## group levels)
        if categorize_groups:
            for g in self.grouping_vars:
                df[g] = pd.Categorical(df[g])
        if categorize_time:
            df["time"] = pd.Categorical(df["time"])

        if sort: # requires copying the df in memory
            df = df.sort_index()

        if store:
            self._data_frame = df

        return df

    def tidy_data_wide(self, store: bool = False) -> pd.DataFrame | None:
        df = self.data_frame

        if df is None:
            Warning(
                f"Unable to make wide table from current data. Try {self.__class__.__name__}.data_frame.pivot() \
                            manually instead."
            )
            return None
        address = ["module", "caller", "variable_name"]

        if not any([addr in df.columns for addr in address]):
            df.reset_index(inplace=True, drop=False)

        address_cols = [col for col in address if col in df.columns]
        new_indices = [col for col in ["time", "record_number"] if col in df]
        new_columns = self.grouping_vars + ["units"] + address_cols

        return df.pivot(
            index = new_indices,
            columns = new_columns
        )


    def to_dict(self, *args, **kwargs):
        return self.tidy_data_long().to_dict(*args, **kwargs)

    @staticmethod
    def from_dict(data: dict, *args, **kwargs):
        # TODO: handle grouping variables, indexing, etc.
        df = pd.DataFrame.from_dict(data, *args, **kwargs)
        return df

if __name__ == '__main__':
    time_series_data = TimeSeriesRecords()

    # take measurements from the "red" group
    red_imap = make_infomap("mod_A", "call_A", "x", "cm", color="red")
    time_series_data.append_by_map(0, red_imap, 15)
    time_series_data.append_by_map(1, red_imap, 22)
    time_series_data.append_by_map(2, red_imap, 18)

    # take measurements from the "blue group (notice: t = 2 is skipped)
    blue_imap = make_infomap("mod_A", "call_A", "x", "cm", color="blue")
    time_series_data.append_by_map(0, blue_imap, value = 15, alt_value = 14.3)
    time_series_data.append_by_map(1, blue_imap, value = 12, alt_value = 11.5)
    time_series_data.append_by_map(3, blue_imap, value = 20, alt_value = 20)

    # take more measurements from the "blue group, from a different address
    blue_imap = make_infomap("mod_A", "call_B", "y", "cm", color="blue")
    time_series_data.append_by_map(0, blue_imap, left_value = 8, right_value = 8.2)
    time_series_data.append_by_map(1, blue_imap, left_value = 5, right_value = 4.9)
    time_series_data.append_by_map(2, blue_imap, left_value = 7, right_value = 6.7)

    xdfl = time_series_data.tidy_data_long()
    print(xdfl) # Default
    xdfw = time_series_data.tidy_data_wide()
    print(xdfw)

    ydfl = time_series_data.tidy_data_long(*[False] * 2, store = True)
    print(ydfl)

    ydfw = time_series_data.tidy_data_wide()
    print(ydfw)


    # play with filtering
    mod_dfs = [ydfl[ydfl["module" == mod]] for mod in ydfl["module"].unique().tolist()]

    ydfl["module"].dtype

    ydfl[
        ydfl["module"].str.contains("mod_A") &
        ydfl["caller"].str.contains("call_A") &
        ydfl["color"].str.contains("red")
    ].dropna(axis = "columns", how = "all")

