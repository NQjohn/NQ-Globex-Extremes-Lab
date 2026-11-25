"""Observable microstructure primitives; no OHLCV delta substitution.

Feed adapters must establish trade aggressor convention and complete windows.
Inputs are already filtered by contract/session and receive-time cutoff.
"""
from math import isfinite


def databento_aggressor(side):
    """Databento side denotes initiating side: B buyer, A seller, N unknown.

    Do not confuse this with the opposite, resting side of an executed quote.
    https://databento.com/docs/schemas/trades
    """
    if side not in {'B', 'A', 'N'}:
        raise ValueError('Unknown Databento side encoding')
    return {'B': 1, 'A': -1, 'N': 0}[side]


def trade_flow(trades):
    """Each (size, aggressor) uses +1 buyer, -1 seller, 0 unknown.

    Unknown volume is explicit; exact delta is unavailable when any is unknown.
    Cumulative delta requires accumulating complete windows from a declared reset.
    """
    buy = sell = unknown = 0.
    for size, side in trades:
        if not isfinite(size) or size <= 0 or side not in {-1, 0, 1}:
            raise ValueError('Invalid trade')
        if side == 1: buy += size
        elif side == -1: sell += size
        else: unknown += size
    return dict(buy_volume=buy, sell_volume=sell, unknown_volume=unknown,
                delta=buy-sell if unknown == 0 else None,
                volume=buy+sell+unknown)


def book_features(bids, asks):
    """Visible MBP levels, best first; microprice is the L1 weighted mid.

    MBP-10 sees only ten levels, not the complete resting book or hidden orders.
    Depth imbalance uses all supplied levels; no claim of order identity.
    """
    if not bids or len(bids) != len(asks) or len(bids) > 10:
        raise ValueError('One to ten matching depth levels required')
    for price, size in [*bids, *asks]:
        if not isfinite(price) or not isfinite(size) or size <= 0:
            raise ValueError('Finite price and positive depth required')
    if any(bids[i][0] <= bids[i+1][0] or asks[i][0] >= asks[i+1][0]
           for i in range(len(bids)-1)) or bids[0][0] >= asks[0][0]:
        raise ValueError('Invalid ordered book')
    bp, bs = bids[0]; ap, ass = asks[0]
    b = sum(s for _, s in bids); a = sum(s for _, s in asks)
    return dict(microprice=(ap*bs+bp*ass)/(bs+ass),
                depth_imbalance=(b-a)/(b+a), visible_levels=len(bids))
