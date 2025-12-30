#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Forex Trading Configuration
Defines market hours and trading session rules
"""

from datetime import datetime, time
import pytz

# Local timezone (Eastern Time)
LOCAL_TZ = pytz.timezone('America/New_York')

# Forex market hours in Eastern Time (EST/EDT)
# Forex market is open 24/5 from Sunday evening to Friday evening
# NOTE: Forex does NOT close for US holidays (Christmas, New Year, etc.)
# The market operates continuously except for weekends
FOREX_MARKET_HOURS = {
    'open': {
        'day': 6,  # Sunday (0=Monday, 6=Sunday)
        'time_est': time(17, 0),  # 5:00 PM EST (standard time)
        'time_edt': time(17, 0),  # 5:00 PM EDT (daylight saving)
    },
    'close': {
        'day': 4,  # Friday (0=Monday, 4=Friday)
        'time_est': time(17, 0),  # 5:00 PM EST (standard time)
        'time_edt': time(17, 0),  # 5:00 PM EDT (daylight saving)
    }
}

# Data update strategy
DATA_UPDATE_CONFIG = {
    # Always fetch today's data even if incomplete (for real-time tracking)
    'fetch_incomplete_day': True,
    
    # Replace last day's data on sync (it might have been incomplete)
    'replace_last_day': True,
    
    # Consider data "fresh" if it's from today or yesterday
    'max_acceptable_age_days': 1,
    
    # On weekends, Friday's data is acceptable
    'weekend_grace_period': True,
}

def is_dst(dt=None):
    """Check if daylight saving time is in effect"""
    if dt is None:
        dt = datetime.now(LOCAL_TZ)
    return bool(dt.dst())

def get_market_open_time():
    """Get forex market open time (Sunday evening)"""
    if is_dst():
        return FOREX_MARKET_HOURS['open']['time_edt']
    else:
        return FOREX_MARKET_HOURS['open']['time_est']

def get_market_close_time():
    """Get forex market close time (Friday evening)"""
    if is_dst():
        return FOREX_MARKET_HOURS['close']['time_edt']
    else:
        return FOREX_MARKET_HOURS['close']['time_est']

def is_market_open(dt=None):
    """
    Check if forex market is currently open
    
    Args:
        dt: datetime object (default: now in local timezone)
        
    Returns:
        bool: True if market is open
    """
    if dt is None:
        dt = datetime.now(LOCAL_TZ)
    
    day_of_week = dt.weekday()  # 0=Monday, 6=Sunday
    current_time = dt.time()
    
    market_open = get_market_open_time()
    market_close = get_market_close_time()
    
    # Market is closed on Saturday
    if day_of_week == 5:  # Saturday
        return False
    
    # Sunday after market open
    if day_of_week == 6:  # Sunday
        return current_time >= market_open
    
    # Friday before market close
    if day_of_week == 4:  # Friday
        return current_time < market_close
    
    # Monday through Thursday - market is open 24 hours
    if 0 <= day_of_week <= 3:
        return True
    
    return False

def should_fetch_today_data():
    """
    Determine if we should fetch today's data (even if incomplete)
    
    Returns:
        bool: True if we should fetch today's data
    """
    now = datetime.now(LOCAL_TZ)
    
    # If market is currently open, fetch today's data
    if is_market_open(now):
        return True
    
    # If market just closed (Friday evening), fetch today's data
    if now.weekday() == 4:  # Friday
        close_time = get_market_close_time()
        if now.time() >= close_time:
            # Within 1 hour of close, still fetch today's data
            return True
    
    return False

def get_expected_latest_date():
    """
    Get the date we expect to have data for
    
    Returns:
        datetime: Expected latest data date
    """
    now = datetime.now(LOCAL_TZ)
    today = now.date()
    day_of_week = now.weekday()
    current_time = now.time()
    
    # Saturday - expect Friday's data
    if day_of_week == 5:
        from datetime import timedelta
        return today - timedelta(days=1)
    
    # Sunday before market open - expect Friday's data
    if day_of_week == 6:
        market_open = get_market_open_time()
        if current_time < market_open:
            from datetime import timedelta
            return today - timedelta(days=2)
    
    # During trading week - expect today's data (even if incomplete)
    if is_market_open(now) or should_fetch_today_data():
        return today
    
    # Otherwise expect yesterday's data
    from datetime import timedelta
    return today - timedelta(days=1)

def calculate_data_age_status(latest_data_date):
    """
    Calculate if data is fresh, acceptable, or stale
    
    Args:
        latest_data_date: date object of latest data
        
    Returns:
        dict: {
            'status': 'fresh' | 'acceptable' | 'stale',
            'message': str,
            'days_old': int,
            'should_prompt_sync': bool
        }
    """
    from datetime import timedelta
    
    now = datetime.now(LOCAL_TZ)
    today = now.date()
    expected_date = get_expected_latest_date()
    
    # Convert to date if datetime
    if isinstance(latest_data_date, datetime):
        latest_data_date = latest_data_date.date()
    
    days_old = (today - latest_data_date).days
    expected_days_old = (today - expected_date).days
    
    # If we have the expected latest date
    if latest_data_date >= expected_date:
        return {
            'status': 'fresh',
            'message': 'Fresh (current data)',
            'days_old': days_old,
            'should_prompt_sync': False,
            'color': '#00ff88'  # Green
        }
    
    # If data is 1 day old but market is open, might be stale
    if days_old == 1 and is_market_open(now):
        return {
            'status': 'acceptable',
            'message': 'Acceptable (1 day old, market open)',
            'days_old': days_old,
            'should_prompt_sync': True,  # Suggest sync
            'color': '#ffd700'  # Yellow
        }
    
    # Weekend with Friday data
    if now.weekday() in [5, 6] and days_old <= 2:
        return {
            'status': 'fresh',
            'message': 'Fresh (Friday data)',
            'days_old': days_old,
            'should_prompt_sync': False,
            'color': '#00ff88'  # Green
        }
    
    # Data is 1 day old, market closed - acceptable
    if days_old == 1:
        return {
            'status': 'acceptable',
            'message': 'Acceptable (1 day old)',
            'days_old': days_old,
            'should_prompt_sync': False,
            'color': '#00ff88'  # Green
        }
    
    # Data is 2+ days old - stale
    return {
        'status': 'stale',
        'message': f'Stale ({days_old} days old)',
        'days_old': days_old,
        'should_prompt_sync': True,
        'color': '#ff4444'  # Red
    }

# Export configuration
__all__ = [
    'LOCAL_TZ',
    'FOREX_MARKET_HOURS',
    'DATA_UPDATE_CONFIG',
    'is_dst',
    'is_market_open',
    'should_fetch_today_data',
    'get_expected_latest_date',
    'calculate_data_age_status',
]
