"""Dashboard de Chocolates: app Streamlit."""

import plotly.express as px
import streamlit as st

import analysis
import data
import favorites
import filters
from texts import t


def build_table(chocolates):
    table = []
    for chocolate in chocolates:
        row = {
            t("col_bar"): chocolate["bar"],
            t("col_maker"): chocolate["maker"],
            t("col_origin"): chocolate["origin"],
            t("col_region"): t("region_" + chocolate["region"]),
            t("col_cocoa"): f"{chocolate['cocoa']:.0f}%",
            t("col_band"): t("band_" + analysis.classify_cocoa(chocolate["cocoa"])),
            t("col_flavors"): ", ".join(chocolate["flavors"]),
            t("col_rating"): chocolate["rating"],
        }
        table.append(row)
    return table


def build_favorites_table(saved):
    table = []
    for key, favorite in saved.items():
        row = {
            t("col_bar"): favorite["bar"],
            t("col_maker"): favorite["maker"],
            t("col_origin"): favorite["origin"],
            t("col_my_rating"): favorite["my_rating"],
            t("col_rating"): favorite["rating"],
            t("col_comment"): favorite["comment"],
        }
        table.append(row)
    return table


def build_map(chocolates):
    countries = analysis.summarize_countries(chocolates)
    for country in countries:
        country["region"] = t("region_" + country["region"])

    world_map = px.choropleth(
        countries,
        locations="code",
        color="region",
        hover_name="country",
        hover_data={"code": False, "reviews": True, "rating": True},
        labels={"region": t("col_region"), "reviews": t("col_reviews"), "rating": t("metric_rating")},
    )
    world_map.update_geos(fitbounds="locations", showframe=False)
    world_map.update_layout(height=350, margin=dict(l=0, r=0, t=0, b=0))
    return world_map


def show_favorites(found):
    """Seção de favoritos: lista (Read) e formulários de Create, Update e Delete."""
    st.subheader(t("favorites_title"))
    saved = favorites.read_favorites()

    # READ
    if len(saved) == 0:
        st.info(t("favorites_empty"))
    else:
        st.caption(t("favorites_my_average", average=analysis.average_my_rating(saved)))
        st.dataframe(build_favorites_table(saved), hide_index=True)

    st.markdown("**" + t("favorites_add") + "**")
    if len(found) == 0:
        st.caption(t("favorites_no_results"))
    else:
        chocolates_by_key = {}
        for chocolate in found:
            chocolates_by_key[favorites.make_key(chocolate)] = chocolate

        new_key = st.selectbox(t("favorites_choose"), list(chocolates_by_key.keys()))
        new_rating = st.number_input(t("favorites_my_rating"), 0.0, 5.0, 3.0, 0.25, key="new_rating")
        new_comment = st.text_input(t("favorites_comment"), key="new_comment")
        if st.button(t("favorites_save")):
            if new_key in saved:
                st.warning(t("favorites_exists"))
            else:
                favorites.add_favorite(saved, chocolates_by_key[new_key], new_rating, new_comment)
                st.toast(t("favorites_added"))
                st.rerun()

    if len(saved) > 0:
        st.markdown("**" + t("favorites_edit") + "**")
        key = st.selectbox(t("favorites_select"), list(saved.keys()))
        current = saved[key]
        edit_rating = st.number_input(
            t("favorites_my_rating"), 0.0, 5.0, current["my_rating"], 0.25, key="edit_rating_" + key
        )
        edit_comment = st.text_input(t("favorites_comment"), current["comment"], key="edit_comment_" + key)

        col_update, col_remove = st.columns(2)
        if col_update.button(t("favorites_update")):
            favorites.update_favorite(saved, key, edit_rating, edit_comment)
            st.toast(t("favorites_updated"))
            st.rerun()
        if col_remove.button(t("favorites_remove")):
            favorites.remove_favorite(saved, key)
            st.toast(t("favorites_removed"))
            st.rerun()


def main():
    st.set_page_config(page_title=t("page_title"), page_icon="🍫", layout="wide")
    st.title(t("title"))

    chocolates = data.load_chocolates()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric(t("metric_total"), len(chocolates))

    average_rating = analysis.calculate_average(chocolates, "rating")
    col2.metric(t("metric_rating"), f"{average_rating:.2f}")

    average_cocoa = analysis.calculate_average(chocolates, "cocoa")
    col3.metric(t("metric_cocoa"), f"{average_cocoa:.0f}%")

    best_origin, best_average = analysis.find_best_origin(chocolates)
    col4.metric(t("metric_best_origin"), best_origin)
    col4.caption(t("best_origin_caption", average=best_average))

    st.subheader(t("map_title"))
    st.plotly_chart(build_map(chocolates), config={"displayModeBar": False})

    st.subheader(t("bands_title"))
    band_cols = st.columns(3)
    averages = analysis.average_rating_by_band(chocolates)
    for col, band in zip(band_cols, analysis.COCOA_BANDS):
        col.metric(t("band_" + band), f"{averages[band]:.2f}")

    st.subheader(t("table_title"))
    col_search, col_region, col_flavors = st.columns(3)
    search = col_search.text_input(t("search_label"))
    region = col_region.selectbox(
        t("region_label"),
        ["all"] + filters.list_regions(chocolates),
        format_func=lambda region: t("region_" + region),
    )
    flavors = col_flavors.multiselect(
        t("flavors_label"),
        filters.list_flavors(chocolates),
        placeholder=t("flavors_placeholder"),
    )

    found = filters.filter_by_region(chocolates, region)
    found = filters.search_by_name(found, search)
    found = filters.filter_by_flavors(found, flavors)
    found = sorted(found, key=lambda chocolate: chocolate["rating"], reverse=True)

    if len(found) == 0:
        st.warning(t("not_found"))
    else:
        st.write(t("found", count=len(found)))
        st.dataframe(build_table(found), hide_index=True)

    show_favorites(found)


if __name__ == "__main__":
    main()