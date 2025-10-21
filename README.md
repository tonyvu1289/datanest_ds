# Sales Forecasting App

Enter an item ID to get sales forecast for November 2015.

## How to Run

### Docker (Recommended)
```bash
docker-compose up
# Access at http://localhost:5000
```

### Local Python
```bash
pip install -r requirements.txt
python app.py
# Access at http://localhost:5000
```

### API Usage
```bash
# Get forecast for item 5037
curl http://localhost:5000/api/predict/5037

# Health check
curl http://localhost:5000/health
```

## Files
- `app.py` - Flask application
- `prediction/test.csv` - Pre-computed predictions
- `items.csv`, `shops.csv` - Reference data
