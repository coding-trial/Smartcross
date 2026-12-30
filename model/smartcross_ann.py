# %% [markdown]
# # Intelligent Traffic Signal Management using an ANN
# **Aim:** train an Artificial Neural Network with backpropagation to predict green-signal time
# for the North, South, East and West roads, with priority for ambulances and fire trucks.
#
# **Note:** the dataset is synthetic. Its green times come from a rule-based policy, so the
# ANN learns to copy that policy. The results do not show real-world optimal timings.

# %% 1. Libraries
import os
import numpy as np, pandas as pd, matplotlib.pyplot as plt, joblib
import tensorflow as tf
from tensorflow import keras
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

keras.utils.set_random_seed(42)          # makes runs repeatable
tf.config.experimental.enable_op_determinism()
os.makedirs("results", exist_ok=True)
DIRS = ["north", "south", "east", "west"]
TARGETS = [f"{d}_green_time_sec" for d in DIRS]
CYCLE, G_MIN, G_MAX = 120, 10, 50

# %% 2. Load and inspect
df = pd.read_csv("SmartCross_Traffic_ANN_Dataset_5000.csv")
print("Shape:", df.shape)
print("Missing values:", df.isna().sum().sum(), "| Duplicate rows:", df.duplicated().sum())
print("Every row totals 120 s:", bool((df[TARGETS].sum(axis=1) == CYCLE).all()))
df.head()

# %% 3. Preprocessing
def make_features(data):
    X = pd.DataFrame(index=data.index)
    # hour is circular (23:00 is next to 00:00), so encode it with sine and cosine
    X["hour_sin"] = np.sin(2 * np.pi * data["hour_of_day"] / 24)
    X["hour_cos"] = np.cos(2 * np.pi * data["hour_of_day"] / 24)
    X["weekend"] = data["day_type"]
    X["rain"] = (data["weather_code"] == 1).astype(int)
    X["fog"] = (data["weather_code"] == 2).astype(int)
    for d in DIRS:
        for f in ["vehicle_count", "lane_count", "heavy_vehicle_count", "queue_length_m",
                  "avg_wait_sec", "pedestrian_count", "emergency_vehicle"]:
            X[f"{d}_{f}"] = data[f"{d}_{f}"]
    return X

X, y = make_features(df), df[TARGETS].astype(float)
# 70% training, 15% validation (to decide when to stop), 15% unseen test
X_train, X_tmp, y_train, y_tmp = train_test_split(X, y, test_size=0.30, random_state=42)
X_val, X_test, y_val, y_test = train_test_split(X_tmp, y_tmp, test_size=0.50, random_state=42)
scaler = StandardScaler().fit(X_train)            # fitted on training data only
S_train, S_val, S_test = (scaler.transform(a) for a in (X_train, X_val, X_test))
print("Train / validation / test:", len(X_train), len(X_val), len(X_test), "| features:", X.shape[1])

# %% 4. Build and train the ANN (backpropagation + Adam)
def train(Xtr, Xva):
    model = keras.Sequential([
        keras.layers.Input(shape=(Xtr.shape[1],)),
        keras.layers.Dense(64, activation="relu"),
        keras.layers.Dense(64, activation="relu"),
        keras.layers.Dense(32, activation="relu"),
        keras.layers.Dense(4)                      # one output per road
    ])
    model.compile(optimizer=keras.optimizers.Adam(0.002), loss="mse", metrics=["mae"])
    stop = keras.callbacks.EarlyStopping(monitor="val_loss", patience=30, restore_best_weights=True)
    slow = keras.callbacks.ReduceLROnPlateau(monitor="val_loss", patience=10, factor=0.5)
    history = model.fit(Xtr, y_train, validation_data=(Xva, y_val), epochs=300,
                        batch_size=32, callbacks=[stop, slow], verbose=0)
    return model, history

model, history = train(S_train, S_val)
model.summary()
print("Epochs run:", len(history.history["loss"]))

# %% 5. Safety layer and emergency vehicle priority
def fit_to_total(p, total):
    """Shift values so each is within 10-50 s and together they equal `total` (whole seconds)."""
    lo, hi = -200.0, 200.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if np.clip(p + mid, G_MIN, G_MAX).sum() > total: hi = mid
        else: lo = mid
    v = np.clip(p + lo, G_MIN, G_MAX)
    whole = np.floor(v).astype(int)
    for i in np.argsort(whole - v)[:int(total - whole.sum())]:
        whole[i] += 1
    return whole

def apply_rules(pred, flags):
    """pred: 4 raw ANN outputs; flags: 4 values, 1 = emergency vehicle on that road."""
    if flags.sum() == 0:
        return fit_to_total(pred, CYCLE)
    e = int(np.argmax(flags))        # the dataset has at most one emergency at a time
    others = [i for i in range(4) if i != e]
    out = np.zeros(4, dtype=int)
    out[e] = G_MAX
    out[others] = fit_to_total(pred[others], CYCLE - G_MAX)
    return out

FLAG_COLS = [f"{d}_emergency_vehicle" for d in DIRS]
raw = model.predict(S_test, verbose=0)
final = np.array([apply_rules(p, f) for p, f in zip(raw, X_test[FLAG_COLS].values)])

# %% 6. Evaluate on unseen test data
def scores(true, pred):
    err = np.abs(true - pred)
    return {"MAE (s)": mean_absolute_error(true, pred),
            "RMSE (s)": mean_squared_error(true, pred) ** 0.5,
            "MSE": mean_squared_error(true, pred),
            "R2": r2_score(true, pred),
            "Within ±2 s (%)": (err <= 2).mean() * 100,
            "Within ±5 s (%)": (err <= 5).mean() * 100}

T = y_test.values
per_road = pd.DataFrame({d.title(): scores(T[:, i], final[:, i]) for i, d in enumerate(DIRS)}).T
print(per_road.round(3))

# Comparisons: is the ANN really better than simpler methods?
linear = LinearRegression().fit(S_train, y_train)
lin_final = np.array([apply_rules(p, f) for p, f in zip(linear.predict(S_test), X_test[FLAG_COLS].values)])
count_cols = [f"{d}_vehicle_count" for d in DIRS] + FLAG_COLS
sc2 = StandardScaler().fit(X_train[count_cols])
small, _ = train(sc2.transform(X_train[count_cols]), sc2.transform(X_val[count_cols]))
small_final = np.array([apply_rules(p, f) for p, f in zip(
    small.predict(sc2.transform(X_test[count_cols]), verbose=0), X_test[FLAG_COLS].values)])
compare = pd.DataFrame({
    "Equal time (30 s each)": scores(T.ravel(), np.full(T.size, 30.0)),
    "Linear regression": scores(T.ravel(), lin_final.ravel()),
    "ANN, counts + emergency only": scores(T.ravel(), small_final.ravel()),
    "ANN, all features": scores(T.ravel(), final.ravel()),
    "ANN, all features, no safety layer": scores(T.ravel(), raw.ravel())}).T
print(compare.round(3).to_string())

# Constraint and priority checks
flags = X_test[FLAG_COLS].values
has = flags.sum(axis=1) == 1
for name, p in [("Raw ANN", raw), ("After safety layer", final)]:
    ok = ((np.abs(p.sum(axis=1) - CYCLE) < 0.5) & (p >= G_MIN - 1e-6).all(1) & (p <= G_MAX + 1e-6).all(1)).mean()
    pri = (np.round(p[has][flags[has] == 1]) >= G_MAX).mean()
    print(f"{name}: valid timings {ok*100:.1f}% | emergency road gets 50 s or more {pri*100:.1f}% of {has.sum()} cases")
normal = ~has
print(f"Longest green goes to the same road as the target (no emergency): "
      f"{(final[normal].argmax(1) == T[normal].argmax(1)).mean()*100:.1f}%")
per_road.to_csv("results/metrics_per_road.csv"); compare.to_csv("results/model_comparison.csv")

# %% 7. Graph: training and validation loss
plt.figure(figsize=(7, 4))
plt.plot(history.history["loss"], label="Training")
plt.plot(history.history["val_loss"], label="Validation")
plt.yscale("log"); plt.xlabel("Epoch"); plt.ylabel("MSE loss (log scale)")
plt.title("Learning curve"); plt.legend(); plt.tight_layout()
plt.savefig("results/1_loss_curve.png", dpi=150); plt.show()

# %% 8. Graph: actual vs predicted
fig, ax = plt.subplots(2, 2, figsize=(9, 8))
for i, (a, d) in enumerate(zip(ax.ravel(), DIRS)):
    a.scatter(T[:, i], final[:, i], s=8, alpha=0.4)
    a.plot([10, 50], [10, 50], "k--", lw=1)
    a.set(title=f"{d.title()}  (R² = {per_road.loc[d.title(), 'R2']:.3f})",
          xlabel="Target green (s)", ylabel="Predicted green (s)")
plt.tight_layout(); plt.savefig("results/2_actual_vs_predicted.png", dpi=150); plt.show()

# %% 9. Graph: traffic density vs predicted green time (test data, no emergencies)
long = pd.concat([pd.DataFrame({
    "road": d.title(),
    "count": X_test[f"{d}_vehicle_count"].values[normal],
    "per_lane": (X_test[f"{d}_vehicle_count"] / X_test[f"{d}_lane_count"]).values[normal],
    "green": final[normal, i]}) for i, d in enumerate(DIRS)])
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
for a, col, label, width in [(ax[0], "count", "Vehicles waiting", 5), (ax[1], "per_lane", "Vehicles per lane", 2)]:
    a.scatter(long[col], long["green"], s=6, alpha=0.15)
    g = long.groupby((long[col] // width) * width + width / 2)["green"].agg(["mean", "size"])
    g = g[g["size"] >= 15]
    a.plot(g.index, g["mean"], "o-", color="darkred", label="Average")
    a.set(xlabel=label, ylabel="Predicted green (s)", title=f"{label} vs green time"); a.legend()
plt.tight_layout(); plt.savefig("results/3_density_vs_green.png", dpi=150); plt.show()
print("Correlation with predicted green:", long[["count", "per_lane", "green"]].corr()["green"].round(3).to_dict())

# %% 10. Graph: controlled experiment - only North traffic changes
base = df[df.emergency_vehicle_present == 0]
typical = base.median(numeric_only=True)
for d in DIRS:   # make all four roads identical
    for f in ["vehicle_count", "lane_count", "heavy_vehicle_count", "queue_length_m", "avg_wait_sec", "pedestrian_count"]:
        typical[f"{d}_{f}"] = np.median(base[[f"{x}_{f}" for x in DIRS]].values)
typical["weather_code"] = 0
counts = np.arange(5, 46)
sweep = pd.DataFrame([typical] * len(counts)).reset_index(drop=True)
sweep["north_vehicle_count"] = counts
# queue length and heavy vehicles grow with the number of vehicles
sweep["north_queue_length_m"] = counts * (base.north_queue_length_m.sum() / base.north_vehicle_count.sum())
sweep["north_heavy_vehicle_count"] = np.minimum(counts, np.round(counts * base.north_heavy_vehicle_count.sum() / base.north_vehicle_count.sum()))
SX = make_features(sweep)
res = np.array([apply_rules(p, np.zeros(4)) for p in model.predict(scaler.transform(SX), verbose=0)])
plt.figure(figsize=(7, 4))
for i, d in enumerate(DIRS):
    plt.plot(counts, res[:, i], label=d.title())
plt.xlabel("Vehicles waiting on North (other roads fixed)"); plt.ylabel("Green time (s)")
plt.title("Effect of North traffic density"); plt.legend(); plt.tight_layout()
plt.savefig("results/4_north_sweep.png", dpi=150); plt.show()

# %% 11. Try your own scenario, with ambulance / fire truck priority
def predict_signal(counts, emergency_road=None, vehicle="ambulance"):
    row = typical.copy()
    for d, c in zip(DIRS, counts):
        row[f"{d}_vehicle_count"] = c
        row[f"{d}_queue_length_m"] = c * 4.4
        row[f"{d}_heavy_vehicle_count"] = min(8, round(c * 0.2))
        row[f"{d}_emergency_vehicle"] = int(d == emergency_road)
    Xn = make_features(pd.DataFrame([row]))
    out = apply_rules(model.predict(scaler.transform(Xn), verbose=0)[0], Xn[FLAG_COLS].values[0])
    title = f"{vehicle} on {emergency_road}" if emergency_road else "normal traffic"
    print(f"Vehicles N,S,E,W = {counts} ({title})")
    print("  Green seconds:", {d.title(): int(v) for d, v in zip(DIRS, out)})
    if emergency_road:
        order = [emergency_road] + [d for d in DIRS if d != emergency_road]
        print("  Serve in this order:", " -> ".join(x.title() for x in order))

predict_signal([15, 8, 40, 5])
predict_signal([15, 8, 40, 5], "west", "ambulance")
predict_signal([30, 12, 10, 25], "south", "fire truck")

# %% 12. Save the model for the SmartCross project
model.save("results/smartcross_ann.keras")
joblib.dump(scaler, "results/scaler.joblib")
