from flask import Flask, render_template, request, jsonify
import pandas as pd

app = Flask(__name__)

# Global variables to store data
predictions_df = None
items_df = None
shops_df = None


def load_data():
    """Load all necessary data on application startup"""
    global predictions_df, items_df, shops_df
    
    try:
        # Load prediction results
        predictions_df = pd.read_csv('prediction/test.csv', index_col=0)
        
        # Load reference data
        items_df = pd.read_csv('items.csv')
        shops_df = pd.read_csv('shops.csv')
        
        print(f"Loaded {len(predictions_df)} predictions")
        print(f"Available items: {len(items_df)}")
        print(f"Available shops: {len(shops_df)}")
        
    except Exception as e:
        print(f"Error loading data: {e}")
        raise e


@app.route('/')
def index():
    """Main page with item input form"""
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():
    """Handle prediction request for a specific item_id"""
    try:
        # Get item_id from form
        item_id = request.form.get('item_id')
        
        if not item_id:
            return render_template('results.html',
                                   error="Please enter an item ID")
        
        try:
            item_id = int(item_id)
        except ValueError:
            return render_template('results.html',
                                   error="Item ID must be a number")
        
        # Check if item exists
        if item_id not in items_df['item_id'].values:
            available_items = sorted(items_df['item_id'].unique())[:10]
            error_msg = (f"Item ID {item_id} not found. "
                         f"Available items include: {available_items}...")
            return render_template('results.html', error=error_msg)
        
        # Filter predictions for this item
        item_predictions = predictions_df[
            predictions_df['item_id'] == item_id
        ].copy()
        
        if item_predictions.empty:
            error_msg = f"No predictions found for item ID {item_id}"
            return render_template('results.html', error=error_msg)
        
        # Add shop names if available
        if 'shop_name' in shops_df.columns:
            item_predictions = item_predictions.merge(
                shops_df[['shop_id', 'shop_name']],
                on='shop_id',
                how='left'
            )
        
        # Prepare simple results - just the predictions list
        pred_cols = ['shop_id', 'item_cnt_month']
        predictions_list = item_predictions[pred_cols].round(2)
        results = {
            'item_id': item_id,
            'predictions': predictions_list.to_dict('records')
        }
        
        return render_template('results.html', results=results)
        
    except Exception as e:
        error_msg = f"An error occurred: {str(e)}"
        return render_template('results.html', error=error_msg)


@app.route('/api/predict/<int:item_id>')
def api_predict(item_id):
    """API endpoint for programmatic access"""
    try:
        # Check if item exists
        if item_id not in items_df['item_id'].values:
            return jsonify({'error': f'Item ID {item_id} not found'}), 404
        
        # Filter predictions for this item
        item_predictions = predictions_df[predictions_df['item_id'] == item_id]
        
        if item_predictions.empty:
            error_msg = f'No predictions found for item ID {item_id}'
            return jsonify({'error': error_msg}), 404
        
        # Get simple shop-level predictions
        shop_cols = ['shop_id', 'item_cnt_month']
        predictions = item_predictions[shop_cols].round(2).to_dict('records')
        
        return jsonify({
            'item_id': item_id,
            'forecast_month': '2015-11',
            'predictions': predictions
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/health')
def health():
    """Health check endpoint"""
    pred_count = len(predictions_df) if predictions_df is not None else 0
    return jsonify({
        'status': 'healthy',
        'predictions_loaded': predictions_df is not None,
        'total_predictions': pred_count
    })


if __name__ == '__main__':
    # Load data on startup
    load_data()
    
    # Run the app
    app.run(debug=True, host='0.0.0.0', port=5000)
