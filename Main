import streamlit as st
import pandas as pd
import time

from tvDatafeed import TvDatafeed, Interval

# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(page_title="TradingView MACD Scanner")

st.title("📈 NSE MACD Bullish Crossover Scanner")

# =========================================================
# SESSION STATE
# =========================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# =========================================================
# LOGIN SECTION
# =========================================================

st.sidebar.header("TradingView Login")

email = st.sidebar.text_input("TradingView Email")

password = st.sidebar.text_input(
    "TradingView Password",
    type="password"
)

# =========================================================
# LOGIN BUTTON
# =========================================================

if st.sidebar.button("Login"):

    try:

        # =============================================
        # LOGIN TO TVDATAFEED
        # =============================================

        tv = TvDatafeed(email, password)

        # =============================================
        # TEST CONNECTION
        # =============================================

        test_data = tv.get_hist(
            symbol='RELIANCE',
            exchange='NSE',
            interval=Interval.in_daily,
            n_bars=2
        )

        if test_data is not None and len(test_data) > 0:

            st.session_state.logged_in = True
            st.session_state.tv = tv

            st.success("✅ TradingView Login Successful")

        else:

            st.error("❌ Login Failed")

    except Exception as e:

        st.error(f"❌ Login Error: {e}")

# =========================================================
# FILE UPLOAD AFTER LOGIN
# =========================================================

if st.session_state.logged_in:

    st.subheader("Upload Excel File")

    uploaded_file = st.file_uploader(
        "Upload Excel containing MACD settings",
        type=["xlsx"]
    )

    # =====================================================
    # PROCESS FILE
    # =====================================================

    if uploaded_file is not None:

        try:

            # =============================================
            # READ EXCEL
            # =============================================

            df = pd.read_excel(
                uploaded_file,
                sheet_name="Sheet1"
            )

            st.write("Uploaded Data")

            st.dataframe(
                df[['Stock',
                    'Fast EMA',
                    'Slow EMA',
                    'Signal EMA']]
            )

            tv = st.session_state.tv

            bullish_stocks = []

            # =============================================
            # LOOP THROUGH STOCKS
            # =============================================

            progress_bar = st.progress(0)

            total_rows = len(df)

            for idx, row in df.iterrows():

                try:

                    symbol = str(row['Stock']).strip()

                    fast = int(row['Fast EMA'])
                    slow = int(row['Slow EMA'])
                    signal = int(row['Signal EMA'])

                    # =====================================
                    # FETCH NSE DATA
                    # =====================================

                    data = tv.get_hist(
                        symbol=symbol,
                        exchange='NSE',
                        interval=Interval.in_daily,
                        n_bars=200
                    )

                    if data is None or len(data) < slow:

                        continue

                    # =====================================
                    # CALCULATE EMA
                    # =====================================

                    data['EMA_FAST'] = (
                        data['close']
                        .ewm(span=fast, adjust=False)
                        .mean()
                    )

                    data['EMA_SLOW'] = (
                        data['close']
                        .ewm(span=slow, adjust=False)
                        .mean()
                    )

                    # =====================================
                    # CALCULATE MACD
                    # =====================================

                    data['MACD'] = (
                        data['EMA_FAST']
                        - data['EMA_SLOW']
                    )

                    # =====================================
                    # SIGNAL LINE
                    # =====================================

                    data['SIGNAL'] = (
                        data['MACD']
                        .ewm(span=signal, adjust=False)
                        .mean()
                    )

                    # =====================================
                    # PREVIOUS DAY
                    # =====================================

                    prev_macd = data['MACD'].iloc[-2]
                    prev_signal = data['SIGNAL'].iloc[-2]

                    # =====================================
                    # CURRENT DAY
                    # =====================================

                    curr_macd = data['MACD'].iloc[-1]
                    curr_signal = data['SIGNAL'].iloc[-1]

                    # =====================================
                    # BULLISH CROSSOVER
                    # =====================================

                    bullish_cross = (
                        prev_macd <= prev_signal
                        and
                        curr_macd > curr_signal
                    )

                    # =====================================
                    # STORE RESULT
                    # =====================================

                    if bullish_cross:

                        bullish_stocks.append({

                            "Stock": symbol,

                            "Fast EMA": fast,

                            "Slow EMA": slow,

                            "Signal EMA": signal,

                            "Previous MACD":
                                round(prev_macd, 4),

                            "Previous Signal":
                                round(prev_signal, 4),

                            "Current MACD":
                                round(curr_macd, 4),

                            "Current Signal":
                                round(curr_signal, 4),

                            "Status":
                                "✅ Bullish Crossover"

                        })

                except Exception as stock_error:

                    st.warning(
                        f"{symbol} Error: {stock_error}"
                    )

                progress_bar.progress(
                    (idx + 1) / total_rows
                )

            # =================================================
            # OUTPUT SECTION
            # =================================================

            st.subheader(
                "📈 Stocks Giving Bullish MACD Crossover"
            )

            if len(bullish_stocks) > 0:

                result_df = pd.DataFrame(
                    bullish_stocks
                )

                # =========================================
                # GREEN HIGHLIGHT
                # =========================================

                def green_highlight(x):

                    return [
                        'background-color: lightgreen'
                    ] * len(x)

                st.dataframe(

                    result_df.style.apply(
                        green_highlight,
                        axis=1
                    )

                )

                st.success(
                    f"✅ {len(result_df)} Bullish Crossovers Found"
                )

            else:

                st.warning(
                    "No Bullish MACD Crossovers Found"
                )

        except Exception as e:

            st.error(f"File Error: {e}")
