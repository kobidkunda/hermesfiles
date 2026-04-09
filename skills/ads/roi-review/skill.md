# roi-review

## Description
Analyzes Meta and Google Ads ROI across campaigns.

## Configuration
allowed_agents:
  - ads

## Execution
1. Fetch spending data from Meta/Google Ads.
2. Fetch conversion data from GA4.
3. Calculate ROI per campaign.
4. Write report to ops/reports/roi-review.md.
5. Notify Ads Telegram group.
