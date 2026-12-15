"""從蒸汽機關車的實錄裁出遊戲用的排汽聲與怠速聲（用 Blender 內建的 aud 模組解碼、編碼，不需另裝 ffmpeg）。

來源（Freesound，檔案不放進版本庫，請自行下載到同一個資料夾）：
  125211  keithpeter「steam-train-leaving-moor-st-station」  CC0
          英國 Hall 級 4-6-0 從車站起步：45 s 起是一聲一聲由慢到快的排汽聲
  686062  relwin「d_s480_idle」（Durango & Silverton 480 號）  CC0
          蒸汽機關車停著怠速：持續的嘶汽聲，帶緩慢起伏

用法：
  blender -b --factory-startup -P tools/audio/cut_steam.py -- <放原始 mp3 的資料夾>
輸出到 public/sfx/：chuff_h1–4（起步的重排汽）、chuff_m1–4（中速）、chuff_l1–3（較快時的短排汽）、idle
"""
import os
import sys

import aud
import numpy as np

SRC = sys.argv[sys.argv.index('--') + 1]
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'public', 'sfx')


def load(name):
    s = aud.Sound(os.path.join(SRC, name))
    sr = int(s.specs[0])
    return s.data().mean(axis=1).astype(np.float32), sr


def save(name, x, sr, bitrate=96000):
    snd = aud.Sound.buffer(np.ascontiguousarray(x.reshape(-1, 1), dtype=np.float32), sr)
    path = os.path.join(OUT, name + '.mp3')
    snd.write(path, aud.RATE_44100, aud.CHANNELS_MONO, aud.FORMAT_S16, aud.CONTAINER_MP3, aud.CODEC_MP3, bitrate)
    print('WROTE', name, round(len(x) / sr, 2), 's', os.path.getsize(path))


def cut(x, sr, t0, t1, fade_in=0.006, fade_out=0.25, peak=0.85):
    y = x[int(t0 * sr):int(t1 * sr)].copy()
    n_in, n_out = int(fade_in * sr), int(fade_out * sr)
    y[:n_in] *= np.linspace(0, 1, n_in)
    y[-n_out:] *= np.linspace(1, 0, n_out) ** 2
    return y * (peak / max(1e-6, np.abs(y).max()))


dep = os.path.join(SRC, '125211_1848966.mp3')
if os.path.exists(dep):
    x, sr = load('125211_1848966.mp3')
    # 每一聲排汽的起點（由能量包絡量出），起點前留 30 ms
    heavy = [(46.52, 47.46), (47.47, 48.31), (48.32, 49.06), (49.07, 49.81)]
    mid = [(50.52, 51.12), (51.12, 51.77), (51.77, 52.32), (52.92, 53.42)]
    light = [(54.47, 54.97), (54.97, 55.42), (55.87, 56.37)]
    for tag, cuts, fo in (('h', heavy, 0.3), ('m', mid, 0.2), ('l', light, 0.15)):
        for i, (a, b) in enumerate(cuts):
            save(f'chuff_{tag}{i + 1}', cut(x, sr, a, b, fade_out=fo), sr)

idle = os.path.join(SRC, '686062_1024769.mp3')
if os.path.exists(idle):
    a, b = 13.5, 28.0      # 這一段音量平穩，沒有突發聲響
    x, sr = load('686062_1024769.mp3')
    y = x[int(a * sr):int(b * sr)].copy()
    # 首尾交叉淡化，循環播放時聽不到接縫
    n = int(0.6 * sr)
    k = np.linspace(0, 1, n)
    y[:n] = y[:n] * k + y[-n:] * (1 - k)
    y = y[:-n]
    save('idle', y * (0.7 / max(1e-6, np.abs(y).max())), sr, bitrate=112000)
