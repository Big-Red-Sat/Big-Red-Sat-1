import os
import pathlib
import numpy as np
import matplotlib.pyplot as plt
import scienceplots
import pandas as pd
plt.style.use(['science', 'ieee'])


def adc_to_voltage(adc_code, ref_voltage=3.29, max_bin=2**8, gain=0.5, bias_voltage=0.0):
    return (((ref_voltage * adc_code) / float(max_bin - 1)) - bias_voltage) / gain


def adc_to_current(adc_code, gain=200.0, ref_voltage=3.29, max_bin=2**8, sense_res=0.51):
    v = adc_to_voltage(adc_code, ref_voltage=ref_voltage, max_bin=max_bin, gain=1)
    return ((v / gain) / sense_res) * 1000.0


pixel_area = 0.058
current_density = 100
post_gaas_performance = r"GaAs_Assembled\GaAs_PostVibe\9Dec23.txt"
post_p1_performance = r"P1_Assembled\X018_PostVibe\9Dec2023.txt"
post_p2_performance = r"P2_Assembled\X016_PostVibe\9Dec2023.txt"
post_p3_performance = r"P3_Assembled\X002_PostVibe\9Dec23.txt"

pre_gaas_performance = r"GaAs_Assembled\GaAs_PreVibe\1Dec2023.txt"
pre_p1_performance = r"P1_Assembled\X018_InSatellite\1Dec2023.txt"
pre_p2_performance = r"P2_Assembled\X016_InSatellite\1Dec2023.txt"
pre_p3_performance = r"P3_Assembled\X002_InSatellite\1Dec2023.txt"


def plot_save_curves(curve_file, perov, id, test):
    forward_curves = []
    reverse_curves = []
    lines = []
    with open(curve_file, 'r') as f:
        for line in f.readlines():
            lines.append(line)

    fig, ax = plt.subplots(1, 1)
    fig2, ax2 = plt.subplots(1, 1)

    output_data = {
        "File": [],
        "ID": [],
        "Pixel": [],
        "Active Area": [],
        "Direction": [],
        "Voc": [],
        "Jsc": [],
        "Vmax": [],
        "Jmax": [],
        "FF": [],
        "Eff": [],
    }

    for i in range(0, len(lines), 18):
        curve = lines[i:i+18]
        if "DOWN" in curve[0]:
            curve_points = [[int(x.split(",")[1].split(":")[1]), int(x.split(",")[2].split(":")[1])] for x in curve[2:]]
            PixelArea = (30 if not perov else pixel_area)
            voltage = [adc_to_voltage(x[0], gain=1 if perov else 0.25) for x in curve_points]
            current = [adc_to_current(x[1]) / PixelArea for x in curve_points]
            if perov:
                voltage = voltage[10:] + voltage[:10]
                current = current[10:] + current[:10]
            voltage = np.array(voltage)
            current = np.array(current)
            reverse_curves.append([voltage, current])
            power = voltage * current
            mpp_idx = max(enumerate(power), key=lambda x: x[1])[0]
            voc = voltage[-1]
            jsc = current[0]
            mpp_v = voltage[mpp_idx]
            mpp_i = current[mpp_idx]
            mpp_p = mpp_v * mpp_i
            mpp_j = power[mpp_idx]
            ff = (mpp_p / ((voc * jsc) + 1e-7)) * 100.0
            eff = ((mpp_v * mpp_i) / 100.0) * 100.0
            output_data["File"].append(curve_file)
            output_data["Direction"].append("Reverse")
            output_data["ID"].append(id)
            output_data["Active Area"].append(30 if not perov else pixel_area)
            output_data["Voc"].append(voc)
            output_data["Jsc"].append(jsc)
            output_data["Vmax"].append(mpp_v)
            output_data["Jmax"].append(mpp_j)
            output_data["FF"].append(ff)
            output_data["Eff"].append(eff)
            output_data["Pixel"].append(curve[1].split(":")[1].strip())
            ax2.plot(voltage, current, label=f"Pixel {curve[1].split(":")[1].strip()}: {eff:.2f}\%")
        if "UP" in curve[0]:
            curve_points = [[int(x.split(",")[1].split(":")[1]), int(x.split(",")[2].split(":")[1])] for x in curve[2:]]
            voltage = [adc_to_voltage(x[0],  gain=1 if perov else 0.25) for x in curve_points]
            current = [adc_to_current(x[1]) / (30 if not perov else pixel_area) for x in curve_points]
            if perov:
                voltage = voltage[6:] + voltage[0:6]
                current = current[6:] + current[0:6]
            voltage = np.array(voltage)
            current = np.array(current)
            forward_curves.append([voltage, current])
            power = voltage * current
            mpp_idx = max(enumerate(power), key=lambda x: x[1])[0]
            voc = voltage[0]
            jsc = current[-1]
            mpp_v = voltage[mpp_idx]
            mpp_i = current[mpp_idx]
            mpp_p = mpp_v * mpp_i
            mpp_j = power[mpp_idx]
            ff = (mpp_p / ((voc * jsc) + 1e-7)) * 100.0
            eff = ((mpp_v * mpp_i) / 100.0) * 100.0
            output_data["File"].append(curve_file)
            output_data["Direction"].append("Forward")
            output_data["ID"].append(id)
            output_data["Active Area"].append(30 if not perov else pixel_area)
            output_data["Voc"].append(voc)
            output_data["Jsc"].append(jsc)
            output_data["Vmax"].append(mpp_v)
            output_data["Jmax"].append(mpp_j)
            output_data["FF"].append(ff)
            output_data["Eff"].append(eff)
            output_data["Pixel"].append(curve[1].split(":")[1].strip())
            ax.plot(voltage, current, label=f"Pixel {curve[1].split(":")[1].strip()}: {eff:.2f}\%")
            if id == "GaAs":
                break
    ax2.set_xlabel("Voltage (V)")
    ax2.set_ylabel("Current Density ($mA cm^{-2}$)")
    ax2.set_title(f"{id} {test} Vibe Test Performance - Reverse Sweep")
    ax2.legend()
    fig2.tight_layout()
    fig2.savefig(os.path.join(pathlib.Path(curve_file).parent, f"{id}_Reverse.png"), dpi=500)
    ax2.clear()
    ax.set_xlabel("Voltage (V)")
    ax.set_ylabel("Current Density ($mA cm^{-2}$)")
    ax.set_title(f"{id} {test} Vibe Test Performance - Forward Sweep")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(pathlib.Path(curve_file).parent, f"{id}_Forward.png"), dpi=500)
    ax.clear()
    pd.DataFrame(output_data).to_excel(os.path.join(pathlib.Path(curve_file).parent, f"{id}.xlsx"))


plot_save_curves(post_p1_performance, True, "X018", "Post")
plot_save_curves(post_p2_performance, True, "X016", "Post")
plot_save_curves(post_p3_performance, True, "X002", "Post")
plot_save_curves(post_gaas_performance, False, "GaAs", "Post")

plot_save_curves(pre_p1_performance, True, "X018", "Pre")
plot_save_curves(pre_p2_performance, True, "X016", "Pre")
plot_save_curves(pre_p3_performance, True, "X002", "Pre")
plot_save_curves(pre_gaas_performance, False, "GaAs", "Pre")