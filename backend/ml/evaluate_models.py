import asyncio
import pandas as pd
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, recall_score, precision_score
from statsmodels.tsa.arima.model import ARIMA
from sklearn.ensemble import IsolationForest
from database import get_database, connect_to_mongo, close_mongo_connection
from ml.pipelines.data_pipeline import get_historical_data
from ml.models.anomaly_model import train_anomaly_model, predict_anomaly

async def evaluate_models():
    print("📊 Starting Model Evaluation Suite...")
    await connect_to_mongo()
    db = get_database()
    
    products = await db.products.find({}).limit(10).to_list(length=10)
    
    if not products:
        print("❌ No products found.")
        return

    # Load True Anomalies
    try:
        true_anomalies_df = pd.read_csv("ml/utils/true_anomalies.csv")
        true_anomalies_df['date'] = pd.to_datetime(true_anomalies_df['date'])
    except Exception as e:
        print(f"❌ Error loading true anomalies: {e}")
        return

    arima_maes = []
    arima_rmses = []
    
    detected_anomalies_total = 0
    true_anomalies_total = len(true_anomalies_df)
    correctly_caught_anomalies = 0

    for product in products:
        prod_id = str(product["_id"])
        print(f"\n🔍 Evaluating Product: {prod_id}")
        
        df = await get_historical_data(prod_id)
        if len(df) < 100:
            print(f"Skipping {prod_id}, not enough data.")
            continue
            
        # -----------------------------
        # ARIMA EVALUATION (Train/Test Split)
        # -----------------------------
        series = df['quantity'].values
        split_idx = int(len(series) * 0.8)
        train, test = series[:split_idx], series[split_idx:]
        
        try:
            # Fit ARIMA
            model = ARIMA(train, order=(5, 1, 0))
            fitted_model = model.fit()
            
            # Forecast
            forecast = fitted_model.forecast(steps=len(test))
            
            # Metrics
            mae = mean_absolute_error(test, forecast)
            rmse = np.sqrt(mean_squared_error(test, forecast))
            
            arima_maes.append(mae)
            arima_rmses.append(rmse)
            print(f"  📈 ARIMA -> MAE: {mae:.2f} | RMSE: {rmse:.2f}")
        except Exception as e:
            print(f"  ❌ ARIMA failed: {e}")

        # -----------------------------
        # ISOLATION FOREST EVALUATION
        # -----------------------------
        try:
            # Retrain Isolation Forest on entire dataset
            iso_model = train_anomaly_model(df, save_path=f"ml/models/anomaly_test_{prod_id}.pkl")
            
            # Filter true anomalies for this specific product
            prod_true_anoms = true_anomalies_df[true_anomalies_df['product_id'] == prod_id]
            
            # Predict anomalies
            predictions = iso_model.predict(df[['quantity', 'price']])
            # predict returns -1 for anomaly, 1 for normal
            is_anomaly_pred = predictions == -1
            
            detected_indices = np.where(is_anomaly_pred)[0]
            detected_dates = df['timestamp'].iloc[detected_indices].dt.date.values
            
            # Check how many of the true injected anomalies we caught
            caught_for_product = 0
            for _, row in prod_true_anoms.iterrows():
                if row['date'].date() in detected_dates:
                    caught_for_product += 1
                    correctly_caught_anomalies += 1
            
            detected_anomalies_total += len(detected_dates)
            
            print(f"  🚨 IsoForest -> Caught {caught_for_product}/{len(prod_true_anoms)} injected anomalies. Total flagged: {len(detected_dates)}")
            
        except Exception as e:
            print(f"  ❌ IsoForest failed: {e}")

    # Final Summary
    print("\n=============================================")
    print("🏆 FINAL EVALUATION METRICS")
    print("=============================================")
    if arima_maes:
        print(f"ARIMA Average MAE : {np.mean(arima_maes):.2f} units")
        print(f"ARIMA Average RMSE: {np.mean(arima_rmses):.2f} units")
    else:
        print("ARIMA: No valid models trained.")
        
    recall = (correctly_caught_anomalies / true_anomalies_total) * 100 if true_anomalies_total > 0 else 0
    precision = (correctly_caught_anomalies / detected_anomalies_total) * 100 if detected_anomalies_total > 0 else 0
    
    print(f"IsoForest Recall    : {recall:.2f}% ({correctly_caught_anomalies}/{true_anomalies_total})")
    print(f"IsoForest Precision : {precision:.2f}% ({correctly_caught_anomalies}/{detected_anomalies_total})")
    print("=============================================")
    
    # Save the output explicitly to a report file
    with open("ml/evaluation_results.txt", "w") as f:
        f.write("🏆 FINAL EVALUATION METRICS\n")
        f.write(f"ARIMA Average MAE : {np.mean(arima_maes):.2f} units\n")
        f.write(f"ARIMA Average RMSE: {np.mean(arima_rmses):.2f} units\n")
        f.write(f"IsoForest Recall    : {recall:.2f}% ({correctly_caught_anomalies}/{true_anomalies_total})\n")
        f.write(f"IsoForest Precision : {precision:.2f}% ({correctly_caught_anomalies}/{detected_anomalies_total})\n")

    await close_mongo_connection()

if __name__ == "__main__":
    asyncio.run(evaluate_models())
