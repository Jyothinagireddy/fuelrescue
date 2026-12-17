# FuelRescue
Roadside petrol requests that learn which bunks actually deliver.

## Run
    pip install -r requirements.txt
    export HINDSIGHT_API_KEY=your_key     # from ui.hindsight.vectorize.io
            export HINDSIGHT_URL=https://api.hindsight.ai
    python app.py                          # open http://127.0.0.1:5000
Windows PowerShell: `$env:HINDSIGHT_API_KEY="your_key"`
        $env:HINDSIGHT_URL="https://api.hindsight.ai"
## How memory is used
- `retain`: saves each delivery outcome (vehicle, place, time, bunk, result).
- `reflect`: before ranking, returns the usual vehicle and bunks to avoid.

## Demo
1. Choose "late night", find petrol, mark Sri Lakshmi Fuels as failed.
2. Search again: it should move down the list.
3. Untick memory to show the "before" behaviour.

## Limits
Sample bunks and distances, one demo rider, no GPS, payments or bunk login.
Fuel must be carried in approved containers; confirm the legal position before real use.
