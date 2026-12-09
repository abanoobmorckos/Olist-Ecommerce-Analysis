# Findings: Olist Brazilian E-Commerce (2017-2018)

All numbers come from the SQL results in `reports/*.csv` and `reports/key_metrics.csv`.
Revenue = item price + freight of **delivered** orders, in Brazilian reais (BRL). The time
window is January 2017 to August 2018, the complete months in the dataset.

## 1. Growth: fast in 2017, flat in 2018

- 96,211 delivered orders and **BRL 15.37M** revenue in the window; average order value **BRL 159.79**.
- Revenue for Jan-Aug 2018 was **143.4% higher** than Jan-Aug 2017.
- The best month was **November 2017** (Black Friday): BRL 1.15M, +53.6% over October.
- In 2018 monthly revenue stopped growing and stayed between BRL 0.97M and 1.13M.

![Monthly revenue](figures/01_monthly_revenue.png)

## 2. Revenue is spread across many categories

- Top category **health_beauty** has only 9.3% of revenue, followed by watches_gifts (8.8%) and bed_bath_table (7.7%).
- The top 10 categories together make 62.4% of revenue.
- watches_gifts has the highest average item price in the top 10 (BRL 199.04).

![Top categories](figures/02_top_categories.png)

## 3. Late delivery is a regional problem

- Average delivery time is **12.6 days**, and **6.8%** of orders arrive after the estimated date.
- São Paulo (SP), with 40,494 orders, averages 8.8 days and 4.5% late.
- The North-East is much worse: Alagoas (AL) 24.5 days and **21.4% late**, Maranhão (MA) 17.4% late, Sergipe (SE) 15.2% late.
- Rio de Janeiro (RJ) is the second-largest market (12,350 orders) but 12.1% late, almost twice the national rate.

![Late delivery by state](figures/03_late_delivery_by_state.png)

## 4. Late delivery destroys review scores

- Orders delivered on time or early average **4.29 / 5**; late orders average **2.27 / 5**.
- Only 9.3% of on-time orders get a 1-2 star review, against **62.4%** of late orders.
- Even 1-3 days late drops the average to 3.29; 4-7 days late drops it to 2.11.

![Delay vs review](figures/04_delay_vs_review.png)

## 5. Customers rarely come back

- Only **3.0%** of customers placed more than one delivered order (2,801 of 93,358).
- Credit card carries **78.5%** of payment value, with 3.5 installments on average; boleto (bank slip) is 18.0%.
- RFM: the "High-value at risk" segment (high spend, last order about 393 days ago on average) is 14.8% of customers but **27.5% of revenue**.

![Payment mix](figures/05_payment_mix.png)
![RFM segments](figures/06_rfm_segments.png)

## Recommendations

1. **Fix delivery in the North-East and Rio de Janeiro first.** Late orders get 62.4% bad reviews against 9.3% for on-time orders. Better carriers or regional stock in AL, MA, SE, CE and RJ, or more realistic delivery estimates there, should raise review scores directly.
2. **Build a retention program.** With a 3.0% repeat rate, almost all revenue comes from first orders. Win-back offers for the "High-value at risk" segment (27.5% of revenue) and a second-order coupon for new customers are the cheapest growth levers.
3. **Plan for Black Friday and use installments.** November 2017 was 53.6% above October. Stock and logistics capacity should be planned ahead of it, and installment offers on credit card (78.5% of value) can support higher-priced categories like watches_gifts.
