import streamlit as st
import pandas as pd

from tvDatafeed import TvDatafeed, Interval

# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="TradingView MACD Scanner",
    layout="wide"
)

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

email = st.sidebar.text_input(
    "TradingView Email"
)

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
        # LOGIN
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

            st.success(
                "✅ TradingView Login Successful"
            )

        else:

            st.error(
                "❌ Login Failed"
            )

    except Exception as e:

        st.error(
            f"❌ Login Error: {e}"
        )

# =========================================================
# FILE UPLOAD SECTION
# =========================================================

if st.session_state.logged_in:

    st.subheader("📂 Upload Excel File")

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

            st.subheader("📋 Uploaded Data")

            st.dataframe(

                df[
                    [
                        'Stock',
                        'Fast EMA',
                        'Slow EMA',
                        'Signal EMA',
                        'Accuracy %'
                    ]
                ]

            )

            tv = st.session_state.tv

            bullish_stocks = []

            # =============================================
            # PROGRESS BAR
            # =============================================

            progress_bar = st.progress(0)

            total_rows = len(df)

            # =============================================
            # LOOP THROUGH STOCKS
            # =============================================

            for idx, row in df.iterrows():

                try:

                    # =====================================
                    # READ VALUES
                    # =====================================

                    symbol = str(
                        row['Stock']
                    ).strip()

                    fast = int(
                        row['Fast EMA']
                    )

                    slow = int(
                        row['Slow EMA']
                    )

                    signal = int(
                        row['Signal EMA']
                    )

                    accuracy = float(
                        row['Accuracy %']
                    )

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
                    # EMA CALCULATION
                    # =====================================

                    data['EMA_FAST'] = (

                        data['close']

                        .ewm(
                            span=fast,
                            adjust=False
                        )

                        .mean()

                    )

                    data['EMA_SLOW'] = (

                        data['close']

                        .ewm(
                            span=slow,
                            adjust=False
                        )

                        .mean()

                    )

                    # =====================================
                    # MACD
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

                        .ewm(
                            span=signal,
                            adjust=False
                        )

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
                    # STORE RESULTS
                    # =====================================

                    if bullish_cross:

                        bullish_stocks.append({

                            "Stock": symbol,

                            "Accuracy %": accuracy,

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

                # =========================================
                # UPDATE PROGRESS BAR
                # =========================================

                progress_bar.progress(
                    (idx + 1) / total_rows
                )

            # =================================================
            # OUTPUT SECTION
            # =================================================

            st.subheader(
                "📈 Bullish MACD Crossovers"
            )

            if len(bullish_stocks) > 0:

                result_df = pd.DataFrame(
                    bullish_stocks
                )

                # =========================================
                # SORT BY ACCURACY %
                # =========================================

                result_df = result_df.sort_values(

                    by="Accuracy %",

                    ascending=False

                )

                result_df.reset_index(
                    drop=True,
                    inplace=True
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
                    ),

                    use_container_width=True

                )

                st.success(

                    f"✅ {len(result_df)} Bullish Crossovers Found"

                )

            else:

                st.warning(

                    "No Bullish MACD Crossovers Found"

                )

        except Exception as e:

            st.error(
                f"❌ File Error: {e}"
            )
