import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Konfigurera sidan
st.set_page_config(page_title="Logistics Dashboard", page_icon="🚚", layout="wide")

st.title("🚚 Smart Logistics Dashboard")
st.markdown("Interaktiv analys av leveranskedjan för att identifiera förseningar och optimera flöden.")


# 2. Ladda data
@st.cache_data
def load_data():
    try:
        df = pd.read_csv("shipping_data.csv")
        # Byt namn på den krångliga kolumnen för att göra det enklare
        if 'Reached.on.Time_Y.N' in df.columns:
            df.rename(columns={'Reached.on.Time_Y.N': 'Late_Delivery'}, inplace=True)
        return df
    except FileNotFoundError:
        return None


df = load_data()

if df is not None:
    # --- SIDEBAR (Filter) ---
    st.sidebar.header("Filterinställningar")

    # Filter för Fraktsätt (Mode of Shipment)
    shipment_modes = df['Mode_of_Shipment'].unique()
    selected_mode = st.sidebar.multiselect("Välj fraktsätt", shipment_modes, default=shipment_modes)

    # Filter för Produktvikt (Low, Medium, High) - baserat på Product_importance om den finns
    importance_levels = df['Product_importance'].unique()
    selected_importance = st.sidebar.multiselect("Välj produktprioritet", importance_levels, default=importance_levels)

    # Applicera filter
    filtered_df = df[
        (df['Mode_of_Shipment'].isin(selected_mode)) &
        (df['Product_importance'].isin(selected_importance))
        ]

    # --- KPI:er (Nyckeltal) ---
    st.subheader("📊 Övergripande Prestanda")

    # Beräkna statistik på filtrerad data
    total_orders = len(filtered_df)
    # I detta dataset betyder 1 = Försenad (oftast i denna Kaggle-dataset kontext), 0 = I tid
    late_orders = filtered_df[filtered_df['Late_Delivery'] == 1]
    on_time_pct = 100 - (len(late_orders) / total_orders * 100)
    avg_rating = filtered_df['Customer_rating'].mean()

    col1, col2, col3 = st.columns(3)
    col1.metric("Totalt antal ordrar (Filtrerat)", total_orders)
    col1.info("Baserat på dina val i menyn.")

    col2.metric("Leveranser i tid (%)", f"{on_time_pct:.1f}%")
    if on_time_pct < 40:
        col2.warning("Varning: Låg punktlighet!")
    else:
        col2.success("Acceptabel nivå.")

    col3.metric("Snittbetyg från kund", f"{avg_rating:.1f} / 5")

    st.divider()

    # --- GRAFER ---

    # Rad 1 med grafer
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("🚛 Förseningar per Fraktsätt")
        # Vi grupperar för att se hur många som är sena per fraktsätt
        fig_shipment = px.histogram(filtered_df, x="Mode_of_Shipment", color="Late_Delivery",
                                    barmode="group",
                                    title="Leveransstatus per Fraktsätt (0=I tid, 1=Sen)",
                                    color_discrete_map={0: 'green', 1: 'red'})
        st.plotly_chart(fig_shipment, use_container_width=True)

    with c2:
        st.subheader("📦 Produktvikt vs Försening")
        # Är tunga paket oftare sena?
        fig_weight = px.box(filtered_df, x="Late_Delivery", y="Weight_in_gms",
                            title="Viktfördelning: Sena vs I tid",
                            color="Late_Delivery",
                            color_discrete_map={0: 'green', 1: 'red'})
        st.plotly_chart(fig_weight, use_container_width=True)

    # Rad 2
    st.subheader("💰 Rabatter och Kundnöjdhet")
    fig_scatter = px.scatter(filtered_df, x="Discount_offered", y="Weight_in_gms",
                             color="Late_Delivery",
                             title="Samband: Rabattstorlek vs Vikt (Färgkodat på leveransstatus)",
                             opacity=0.5)
    st.plotly_chart(fig_scatter, use_container_width=True)

else:
    st.error("Datafilen saknas. Kontrollera 'shipping_data.csv'.")