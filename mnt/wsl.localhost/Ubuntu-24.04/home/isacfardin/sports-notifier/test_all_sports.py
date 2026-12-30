#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test scraper for all three sports with quick timeout"""

from src.core.espn_scraper import ESPNBrasilScraper
from datetime import datetime

def main():
    print("🏆 Testing All Sports Scraper")
    print("=" * 60)
    
    scraper = ESPNBrasilScraper(timeout=10)
    
    # Test each sport individually with quick timeout
    print("\n🏀 Testing NBA...")
    nba_games = scraper._scrape_nba()
    print(f"   Found {len(nba_games)} NBA games")
    for game in nba_games[:2]:  # Show first 2
        print(f"   - {game['home_team']} vs {game['away_team']} | {game['status']} | {game['time']}")
    
    print("\n🏈 Testing NFL...")
    nfl_games = scraper._scrape_nfl()
    print(f"   Found {len(nfl_games)} NFL games")
    for game in nfl_games[:2]:  # Show first 2
        print(f"   - {game['home_team']} vs {game['away_team']} | {game['status']} | {game['time']}")
    
    print("\n⚽ Testing Soccer...")
    soccer_games = scraper._scrape_soccer()
    print(f"   Found {len(soccer_games)} soccer games")
    for game in soccer_games[:2]:  # Show first 2
        print(f"   - {game['home_team']} vs {game['away_team']} | {game['status']} | {game['time']}")
    
    print(f"\n✅ Total games (not finished): {len(nba_games) + len(nfl_games) + len(soccer_games)}")

if __name__ == "__main__":
    main()
