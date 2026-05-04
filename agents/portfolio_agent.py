def allocate_portfolio(results):
    """
    results = list of dicts:
    [{'stock':..., 'confidence':..., 'signal':...}]
    """

    total_conf = sum(r['confidence'] for r in results if r['signal'] == "BUY")

    allocation = {}

    for r in results:
        if r['signal'] == "BUY" and total_conf > 0:
            weight = r['confidence'] / total_conf
            allocation[r['stock']] = round(weight * 100, 2)
        else:
            allocation[r['stock']] = 0

    return allocation