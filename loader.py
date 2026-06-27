import h5py
import hdf5plugin
import pandas as pd
import pickle

PATH = r"D:\iot-energy-water-monitor\data\iawe.h5"

APPLIANCES = {
    1: "mains_1", 2: "mains_2", 3: "fridge",
    4: "air_conditioner_1", 5: "air_conditioner_2",
    6: "washing_machine", 7: "laptop", 8: "clothes_iron",
    9: "kitchen_outlets", 10: "television", 11: "water_filter",
}

def _friendly_name(item):
    quantity = item[0]
    measure = item[1] if len(item) > 1 else ""
    if quantity == "power" and measure == "active":
        return "active_power"
    if quantity == "power":
        return f"{measure}_power"
    return quantity

def load_meter(meter_num):
    base = f"/building1/elec/meter{meter_num}"
    with h5py.File(PATH, "r") as f:
        table = f[base + "/table"]
        raw = table[:]
        kind = pickle.loads(table.attrs["values_block_0_kind"])
    columns = [_friendly_name(i) for i in kind]
    timestamps = pd.to_datetime(raw["index"])
    df = pd.DataFrame(raw["values_block_0"], columns=columns, index=timestamps)
    df.index.name = "time"
    return df