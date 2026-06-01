import sys

import pandas as pd

sys.path.append("modules")

from modules.simulator import Simulator


def main():
    simulator = Simulator()

    simulator.simulate()

    return (simulator.data_pool.tidy_data_long(), simulator.data_pool.records)


if __name__ == '__main__':
    from pympler import asizeof

    df, og_records = main()

    df_size = asizeof.asizeof(df)
    og_records_size = asizeof.asizeof(og_records)

    ddtight = df.to_dict("tight")
    tight_size = asizeof.asizeof(ddtight)

    ddr = df.to_dict("records")
    records_size = asizeof.asizeof(ddr)

    split_size = asizeof.asizeof(df.to_dict("split"))

    # Need to reset axes to get all the data
    ddict = df.reset_index(drop=False).to_dict()
    dict_size = asizeof.asizeof(ddict)

    reconst_df = pd.DataFrame.from_dict(ddict)

    list_size = asizeof.asizeof(df.to_dict("list"))

    print(
        pd.Series(
            dict(
                original_records=og_records_size,
                df = df_size,
                tight_dict = tight_size,
                list_dict = list_size,
                records_dict = records_size,
                split_dict = split_size
            )
        ).sort_values().reset_index(drop=False, name="size (bytes)")
    )
