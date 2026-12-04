"""Consolidated monthly financial reports and local exports."""

import io
import json
import textwrap
from decimal import Decimal

import pandas as pd
import streamlit as st

from pypdf import PdfWriter
from pypdf.generic import (
    DictionaryObject,
    NameObject,
    DecodedStreamObject,
)

from orchestrator import execute_route, make_route


def money(value):

    if value is None:
        return "N/A"

    amount = Decimal(str(value))

    if amount < 0:
        return f"-${abs(amount):,.2f}"

    return f"${amount:,.2f}"


def percent(value):

    if value is None:
        return "N/A"

    return f"{Decimal(str(value)):.2f}%"


def run_report_tool(agent, tool, month):

    return execute_route(
        make_route(agent, tool, month=month)
    )


def build_report(month):

    sections = [
        (
            "Expense Analysis",
            "expense",
            "monthly_summary"
        ),
        (
            "Budget Analysis",
            "budget",
            "budget_overview"
        ),
        (
            "Subscription Analysis",
            "subscription",
            "subscription_spending"
        ),
        (
            "Financial Health",
            "risk",
            "monthly_health"
        ),
        (
            "Budget Risk",
            "risk",
            "budget_risk"
        )
    ]

    results = {}

    for title, agent, tool in sections:

        results[title] = run_report_tool(
            agent, tool, month
        )

    data = results["Financial Health"].get("data")

    if isinstance(data, dict):
        rows = data.get("rows") or []

    elif isinstance(data, list):
        rows = data

    else:
        rows = []

    health = rows[0] if rows else {}

    summary = {
        "Monthly Income": money(
            health.get("income")
        ),
        "Monthly Expenses": money(
            health.get("expenses")
        ),
        "Net Cash Flow": money(
            health.get("net_cash_flow")
        ),
        "Savings Rate": percent(
            health.get("savings_rate")
        ),
        "Expense-to-Income Ratio": percent(
            health.get("expense_to_income_ratio")
        )
    }

    return {
        "project": "FinPilotAI",
        "period": month,
        "mode": "Local historical analysis",
        "summary": summary,
        "sections": results,
        "limitations": [
            "Historical demonstration data only.",
            "Subscription spending may already be included in expenses.",
            "Budget results depend on configured category limits.",
            "Savings rate is not a verified savings balance.",
            "Not a prediction of future financial outcomes."
        ]
    }


def report_to_csv(report):

    rows = [
        {
            "Period": report["period"],
            "Metric": name,
            "Value": value
        }
        for name, value in report["summary"].items()
    ]

    return pd.DataFrame(rows).to_csv(
        index=False
    ).encode("utf-8")


def report_to_json(report):

    return json.dumps(
        report,
        indent=2,
        default=str,
        ensure_ascii=False
    ).encode("utf-8")


def report_lines(report):

    lines = [
        "FINPILOTAI - MONTHLY FINANCIAL REPORT",
        "",
        "Period: " + report["period"],
        "Mode: " + report["mode"],
        "",
        "EXECUTIVE SUMMARY",
        ""
    ]

    for label, value in report["summary"].items():
        lines.append(f"{label}: {value}")

    for title, result in report["sections"].items():

        lines.extend([
            "",
            title.upper(),
            "-" * 65,
            "Agent: " + str(
                result.get("agent_name", "Unavailable")
            ),
            "Tool: " + str(
                result.get("tool", "Unavailable")
            ),
            ""
        ])

        lines.extend(
            str(
                result.get(
                    "answer",
                    "No result available."
                )
            ).splitlines()
        )

    lines.extend(["", "LIMITATIONS", ""])

    lines.extend(
        "- " + item
        for item in report["limitations"]
    )

    wrapped = []

    for line in lines:

        wrapped.extend(
            textwrap.wrap(
                line,
                width=86
            ) or [""]
        )

    return wrapped


def pdf_escape(text):

    text = text.encode(
        "ascii",
        errors="replace"
    ).decode("ascii")

    return (
        text.replace("\\", "\\\\")
        .replace("(", "\\(")
        .replace(")", "\\)")
    )


def report_to_pdf(report):

    writer = PdfWriter()

    lines = report_lines(report)

    font = DictionaryObject({
        NameObject("/Type"): NameObject("/Font"),
        NameObject("/Subtype"): NameObject("/Type1"),
        NameObject("/BaseFont"): NameObject("/Courier")
    })

    font_ref = writer._add_object(font)

    pages = [
        lines[i:i + 46]
        for i in range(0, len(lines), 46)
    ]

    for number, page_lines in enumerate(pages, 1):

        page = writer.add_blank_page(
            width=612,
            height=792
        )

        page[NameObject("/Resources")] = (
            DictionaryObject({
                NameObject("/Font"): DictionaryObject({
                    NameObject("/F1"): font_ref
                })
            })
        )

        commands = [
            "BT",
            "/F1 10 Tf",
            "14 TL",
            "42 750 Td"
        ]

        for line in page_lines:

            commands.append(
                f"({pdf_escape(line)}) Tj"
            )

            commands.append("T*")

        commands.extend([
            "ET",
            "BT",
            "/F1 9 Tf",
            "42 35 Td",
            (
                f"(FinPilotAI | Page "
                f"{number} of {len(pages)}) Tj"
            ),
            "ET"
        ])

        stream = DecodedStreamObject()

        stream.set_data(
            "\n".join(commands).encode("ascii")
        )

        page[NameObject("/Contents")] = (
            writer._add_object(stream)
        )

    writer.add_metadata({
        "/Title": "FinPilotAI Monthly Financial Report",
        "/Subject": report["period"],
        "/Creator": "FinPilotAI"
    })

    buffer = io.BytesIO()

    writer.write(buffer)

    return buffer.getvalue()


def report_page(months, month_label):

    st.title("Financial Reports")

    st.caption(
        "Consolidate historical financial insights "
        "and export reports locally."
    )

    if not months:

        st.info("No financial periods available.")
        return

    month = st.selectbox(
        "Reporting period",
        months,
        index=(
            months.index("2019-07")
            if "2019-07" in months else 0
        ),
        format_func=month_label,
        key="report_month"
    )

    if st.button(
        "Generate Financial Report",
        type="primary",
        key="generate_report"
    ):

        st.session_state.pop(
            "financial_report", None
        )

        try:

            with st.spinner(
                "Collecting financial insights..."
            ):

                report = build_report(month)

            st.session_state[
                "financial_report"
            ] = report

        except Exception as exc:

            st.error(
                "Report generation failed: "
                + str(exc)
            )

    report = st.session_state.get(
        "financial_report"
    )

    if not report or report["period"] != month:

        st.info(
            "Select a reporting period and generate "
            "a consolidated financial report."
        )

        return

    st.success("Financial report generated.")

    st.subheader("Executive Summary")

    summary = report["summary"]

    a, b, c, d = st.columns(4)

    a.metric(
        "Monthly Income",
        summary["Monthly Income"]
    )

    b.metric(
        "Monthly Expenses",
        summary["Monthly Expenses"]
    )

    c.metric(
        "Net Cash Flow",
        summary["Net Cash Flow"]
    )

    d.metric(
        "Savings Rate",
        summary["Savings Rate"]
    )

    st.metric(
        "Expense-to-Income Ratio",
        summary["Expense-to-Income Ratio"]
    )

    st.divider()

    st.subheader("Multi-Agent Financial Analysis")

    for title, result in report["sections"].items():

        with st.expander(
            title,
            expanded=True
        ):

            st.caption(
                "Agent: "
                + str(result.get("agent_name"))
            )

            st.caption(
                "Tool: "
                + str(result.get("tool"))
            )

            st.text(
                result.get(
                    "answer",
                    "No result available."
                )
            )

    st.divider()

    st.subheader("Download Financial Report")

    filename = f"FinPilotAI_Report_{month}"

    a, b, c = st.columns(3)

    with a:

        st.download_button(
            "Download PDF",
            data=report_to_pdf(report),
            file_name=filename + ".pdf",
            mime="application/pdf",
            key="report_pdf"
        )

    with b:

        st.download_button(
            "Download CSV",
            data=report_to_csv(report),
            file_name=filename + ".csv",
            mime="text/csv",
            key="report_csv"
        )

    with c:

        st.download_button(
            "Download JSON",
            data=report_to_json(report),
            file_name=filename + ".json",
            mime="application/json",
            key="report_json"
        )

    st.divider()

    st.subheader("Report Limitations")

    for limitation in report["limitations"]:
        st.caption(limitation)

    st.caption(
        "Generated locally using the existing "
        "FinPilotAI multi-agent architecture."
    )
