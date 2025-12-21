def pump_recommendation(demand, tank_capacity, pump_flow):
    if demand > 0.6 * tank_capacity:
        hours = demand / pump_flow
        return f"Pump should run for approximately {hours:.2f} hours."
    return "Pump operation not required today."
