import streamlit as st
import pandas as pd
from io import BytesIO

st.set_page_config(
    page_title="Inventory Expiration Filter",
    page_icon="📦",
    layout="wide"
)

st.title("📦 Inventory Expiration Filter")

uploaded_file = st.file_uploader(
    "Upload your inventory Excel file",
    type=["xlsx", "xls"]
)

if uploaded_file is not None:

    try:
        # Read Excel
        df = pd.read_excel(uploaded_file)

        # Check column exists
        if "Peremption" not in df.columns:
            st.error("The column 'Peremption' was not found in this file.")
            st.stop()

        # Convert dates
        df["Peremption"] = pd.to_datetime(
            df["Peremption"],
            errors="coerce"
        )

        # Remove rows without valid dates
        df = df.dropna(subset=["Peremption"])

        # Sort by expiration
        df = df.sort_values("Peremption")

        st.success(f"✅ {len(df):,} products loaded.")

        # Get limits from the file
        min_date = df["Peremption"].min().date()
        max_date = df["Peremption"].max().date()

        st.subheader("Choose expiration period")

        col1, col2 = st.columns(2)

        with col1:
            start_date = st.date_input(
                "From",
                value=min_date,
                min_value=min_date,
                max_value=max_date
            )

        with col2:
            end_date = st.date_input(
                "To",
                value=max_date,
                min_value=min_date,
                max_value=max_date
            )

        # Safety check
        if start_date > end_date:
            st.error("Start date must be before the end date.")
            st.stop()

        # Filter
        filtered_df = df[
            (df["Peremption"] >= pd.Timestamp(start_date)) &
            (df["Peremption"] <= pd.Timestamp(end_date))
        ]

        st.markdown("---")

        st.metric(
            "Matching products",
            f"{len(filtered_df):,}"
        )

        st.dataframe(
            filtered_df,
            use_container_width=True,
            hide_index=True
        )

        # Create Excel in memory
        output = BytesIO()

        with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
            filtered_df.to_excel(
                writer,
                index=False,
                sheet_name="Filtered Inventory"
            )

        output.seek(0)

        st.download_button(
            "📥 Download Filtered Excel",
            data=output,
            file_name=f"Inventory_{start_date}_{end_date}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    except Exception as e:
        st.error(f"Error:\n\n{e}")