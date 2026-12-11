"""Pure Stage 0 PRE-1 endpoint probe specifications and schema-only response summarizers (status, field names, row counts, and date spans only; never emits individual prices).

Written on 2026-12-11 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Section 4, PRE-1 Option 3 (Entry 153), and Entries 156 and 159.
"""
import csv
import io
import json
import xml.etree.ElementTree as ET

NON_FRAME_PROBE_SYMBOL = "SPY"

STAGE0_ENDPOINT_PROBES = (
    {
        "probe_id": "av_monthly_spy",
        "source_id": "alpha_vantage",
        "method": "GET",
        "url_template": f"https://www.alphavantage.co/query?function=TIME_SERIES_MONTHLY&symbol={NON_FRAME_PROBE_SYMBOL}&apikey={{SECRET}}",
        "secret_mode": "query",
        "parser": "alpha_vantage_monthly",
        "description": "Alpha Vantage TIME_SERIES_MONTHLY on non-frame ETF SPY (status, fields, row count, date span only)",
    },
    {
        "probe_id": "av_monthly_adj_spy",
        "source_id": "alpha_vantage",
        "method": "GET",
        "url_template": f"https://www.alphavantage.co/query?function=TIME_SERIES_MONTHLY_ADJUSTED&symbol={NON_FRAME_PROBE_SYMBOL}&apikey={{SECRET}}",
        "secret_mode": "query",
        "parser": "alpha_vantage_monthly_adj",
        "description": "Alpha Vantage TIME_SERIES_MONTHLY_ADJUSTED on non-frame ETF SPY (check dividend column & split/close schema)",
    },
    {
        "probe_id": "av_splits_spy",
        "source_id": "alpha_vantage",
        "method": "GET",
        "url_template": f"https://www.alphavantage.co/query?function=SPLITS&symbol={NON_FRAME_PROBE_SYMBOL}&apikey={{SECRET}}",
        "secret_mode": "query",
        "parser": "alpha_vantage_splits",
        "description": "Alpha Vantage SPLITS on non-frame ETF SPY (status, fields, split event count)",
    },
    {
        "probe_id": "sec_tickers_exchange",
        "source_id": "sec_edgar",
        "method": "GET",
        "url_template": "https://www.sec.gov/files/company_tickers_exchange.json",
        "secret_mode": "sec_ua",
        "parser": "sec_tickers_exchange",
        "description": "SEC EDGAR company_tickers_exchange.json (fields & row count)",
    },
    {
        "probe_id": "sec_xbrl_frame_assets_cy2024q4i",
        "source_id": "sec_edgar",
        "method": "GET",
        "url_template": "https://data.sec.gov/api/xbrl/frames/us-gaap/Assets/USD/CY2024Q4I.json",
        "secret_mode": "sec_ua",
        "parser": "sec_xbrl_frame",
        "description": "SEC EDGAR XBRL frame Assets/USD/CY2024Q4I (fields & filer row count)",
    },
    {
        "probe_id": "sec_bulk_companyfacts_head",
        "source_id": "sec_edgar_bulk_index",
        "method": "HEAD",
        "url_template": "https://www.sec.gov/Archives/edgar/daily-index/xbrl/companyfacts.zip",
        "secret_mode": "sec_ua",
        "parser": "head_only",
        "description": "SEC EDGAR nightly companyfacts.zip HEAD size check before downloading",
    },
    {
        "probe_id": "sec_bulk_submissions_head",
        "source_id": "sec_edgar_bulk_index",
        "method": "HEAD",
        "url_template": "https://www.sec.gov/Archives/edgar/daily-index/bulkdata/submissions.zip",
        "secret_mode": "sec_ua",
        "parser": "head_only",
        "description": "SEC EDGAR nightly submissions.zip HEAD size check before downloading",
    },
    {
        "probe_id": "twse_listed_companies",
        "source_id": "twse_taiwan",
        "method": "GET",
        "url_template": "https://openapi.twse.com.tw/v1/opendata/t187ap03_L",
        "secret_mode": "none",
        "parser": "json_array",
        "description": "TWSE OpenAPI listed companies directory (fields & row count)",
    },
    {
        "probe_id": "twse_monthly_trading_schema",
        "source_id": "twse_taiwan",
        "method": "GET",
        "url_template": "https://openapi.twse.com.tw/v1/exchangeReport/FMSRFK_ALL",
        "secret_mode": "none",
        "parser": "json_array",
        "description": "TWSE OpenAPI monthly trading report FMSRFK_ALL (fields & row count ONLY; zero prices printed)",
    },
    {
        "probe_id": "openfigi_v3_mapping_spy",
        "source_id": "openfigi",
        "method": "POST",
        "url_template": "https://api.openfigi.com/v3/mapping",
        "json_body": [{"idType": "TICKER", "idValue": NON_FRAME_PROBE_SYMBOL, "exchCode": "US", "includeUnlistedEquities": True}],
        "secret_mode": "none",
        "parser": "openfigi_mapping",
        "description": "OpenFIGI v3 mapping probe on non-frame ETF SPY with includeUnlistedEquities=true",
    },
    {
        "probe_id": "gleif_lei_v1_sample",
        "source_id": "gleif_lei",
        "method": "GET",
        "url_template": "https://api.gleif.org/api/v1/lei-records?page%5Bsize%5D=5",
        "secret_mode": "none",
        "parser": "gleif_lei",
        "description": "GLEIF LEI API v1 sample page (fields & total LEI registry count)",
    },
    {
        "probe_id": "fed_board_h15_csv",
        "source_id": "fed_board_ddp",
        "method": "GET",
        "url_template": "https://www.federalreserve.gov/datadownload/Output.aspx?rel=H15&series=bf17364827e38702b42a58cf8eaa3f78&lastobs=5&from=&to=&filetype=csv&label=include&layout=seriescolumn",
        "secret_mode": "none",
        "parser": "csv_table",
        "description": "Federal Reserve Board DDP H.15 5-row CSV schema check",
    },
    {
        "probe_id": "us_treasury_debt_to_penny",
        "source_id": "us_treasury",
        "method": "GET",
        "url_template": "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v2/accounting/od/debt_to_penny?page%5Bsize%5D=5",
        "secret_mode": "none",
        "parser": "treasury_fiscal",
        "description": "U.S. Treasury Fiscal Data v2 debt_to_penny (fields & total row count)",
    },
    {
        "probe_id": "bls_v1_cpiu_2024",
        "source_id": "bls",
        "method": "POST",
        "url_template": "https://api.bls.gov/publicAPI/v1/timeseries/data/",
        "json_body": {"seriesid": ["CUSR0000SA0"], "startyear": "2024", "endyear": "2024"},
        "secret_mode": "none",
        "parser": "bls_json",
        "description": "BLS Public Data API v1 CPI-U 2024 probe (fields & observation count)",
    },
    {
        "probe_id": "bea_dataset_list",
        "source_id": "bea",
        "method": "GET",
        "url_template": "https://apps.bea.gov/api/data/?UserID={SECRET}&method=GetDataSetList&ResultFormat=JSON",
        "secret_mode": "query",
        "parser": "bea_datasets",
        "description": "BEA Data API GetDataSetList (dataset names & count)",
    },
    {
        "probe_id": "bis_sdmx_v2_dataflows",
        "source_id": "bis_bulk",
        "method": "GET",
        "url_template": "https://stats.bis.org/api/v2/structure/dataflow/BIS/all/latest",
        "secret_mode": "none",
        "parser": "sdmx_xml_or_json",
        "description": "BIS SDMX REST API v2 dataflows catalog (status & dataflow count)",
    },
    {
        "probe_id": "ecb_sdmx_exr_usd_2024",
        "source_id": "ecb_sdmx",
        "method": "GET",
        "url_template": "https://data-api.ecb.europa.eu/service/data/EXR/M.USD.EUR.SP00.A?startPeriod=2024-01&endPeriod=2024-06&format=csvdata",
        "secret_mode": "none",
        "parser": "csv_table",
        "description": "ECB Data Portal SDMX monthly USD/EUR FX 6-month CSV probe",
    },
    {
        "probe_id": "eurostat_hicp_ea_2024",
        "source_id": "eurostat_sdmx",
        "method": "GET",
        "url_template": "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/prc_hicp_manr?geo=EA&coicop=CP00&sinceTimePeriod=2024-01",
        "secret_mode": "none",
        "parser": "eurostat_jsonstat",
        "description": "Eurostat Statistics 1.0 JSON-stat HICP EA probe (fields & observation count)",
    },
    {
        "probe_id": "world_bank_v2_usa_gdp",
        "source_id": "world_bank",
        "method": "GET",
        "url_template": "https://api.worldbank.org/v2/country/USA/indicator/NY.GDP.PCAP.KD?format=json&per_page=5",
        "secret_mode": "none",
        "parser": "world_bank_v2",
        "description": "World Bank Indicators API v2 USA GDP per capita probe (fields & total count)",
    },
    {
        "probe_id": "oecd_sdmx_v1_dataflows",
        "source_id": "oecd_sdmx",
        "method": "GET",
        "url_template": "https://sdmx.oecd.org/public/rest/dataflow/all/all/latest?detail=allstubs",
        "secret_mode": "none",
        "parser": "sdmx_xml_or_json",
        "description": "OECD SDMX v1.5 dataflows catalog stubs (status & total OECD dataflow count)",
    },
    {
        "probe_id": "imf_datamapper_usa_gdp",
        "source_id": "imf_sdmx",
        "method": "GET",
        "url_template": "https://www.imf.org/external/datamapper/api/v1/NGDP_RPCH/USA?periods=2024,2025",
        "secret_mode": "none",
        "parser": "imf_datamapper",
        "description": "IMF DataMapper v1 USA Real GDP growth 2-year probe (schema & count)",
    },
    {
        "probe_id": "dbnomics_v22_providers",
        "source_id": "dbnomics",
        "method": "GET",
        "url_template": "https://api.db.nomics.world/v22/providers",
        "secret_mode": "none",
        "parser": "dbnomics_providers",
        "description": "DBnomics v22 official provider directory (measures exact live provider count)",
    },
)


def summarize_probe_response(parser_name, body_bytes, *, http_status=200, content_length_header="", last_modified=""):
    """Pure parser extracting ONLY schema metadata (row_count, field_names, date_span, notes) from a probe response. Never emits individual security prices."""
    if parser_name == "head_only":
        size_mb = ""
        if content_length_header and content_length_header.isdigit():
            size_mb = f"{int(content_length_header) / (1024 * 1024):.2f} MiB"
        return {
            "parse_ok": 200 <= int(http_status) < 400,
            "row_count": 0,
            "total_available": int(content_length_header) if content_length_header.isdigit() else 0,
            "field_names": ["Content-Length", "Last-Modified"],
            "date_span": last_modified,
            "schema_notes": f"HEAD size={size_mb or 'unknown'}; Last-Modified={last_modified or 'unknown'}",
        }

    text = body_bytes.decode("utf-8", errors="replace").strip()
    if not text:
        return {"parse_ok": False, "row_count": 0, "total_available": 0, "field_names": [], "date_span": "", "schema_notes": "empty body"}

    try:
        if parser_name in ("alpha_vantage_monthly", "alpha_vantage_monthly_adj"):
            obj = json.loads(text)
            series_key = next((k for k in obj.keys() if "Monthly" in k and isinstance(obj[k], dict)), None)
            if not series_key:
                return {"parse_ok": False, "row_count": 0, "total_available": 0, "field_names": list(obj.keys()), "date_span": "", "schema_notes": f"missing Monthly key; top keys={list(obj.keys())}"}
            series = obj[series_key]
            dates = sorted(series.keys())
            first_fields = sorted(series[dates[-1]].keys()) if dates else []
            has_div = any("dividend" in f.lower() for f in first_fields)
            return {
                "parse_ok": True,
                "row_count": len(dates),
                "total_available": len(dates),
                "field_names": first_fields,
                "date_span": f"{dates[0]}..{dates[-1]}" if dates else "",
                "schema_notes": f"series_key={series_key}; has_dividend_column={'yes' if has_div else 'no'}",
            }

        if parser_name == "alpha_vantage_splits":
            obj = json.loads(text)
            rows = obj.get("data") if isinstance(obj, dict) else None
            if not isinstance(rows, list):
                return {"parse_ok": False, "row_count": 0, "total_available": 0, "field_names": list(obj.keys()) if isinstance(obj, dict) else [], "date_span": "", "schema_notes": "missing data list"}
            fields = sorted(rows[0].keys()) if rows else []
            dates = sorted(str(r.get("effective_date", "")) for r in rows if r.get("effective_date"))
            return {
                "parse_ok": True,
                "row_count": len(rows),
                "total_available": len(rows),
                "field_names": fields,
                "date_span": f"{dates[0]}..{dates[-1]}" if dates else "none",
                "schema_notes": f"symbol={obj.get('symbol', '')}; split_events={len(rows)}",
            }

        if parser_name == "sec_tickers_exchange":
            obj = json.loads(text)
            fields = obj.get("fields", [])
            data = obj.get("data", [])
            return {
                "parse_ok": isinstance(fields, list) and isinstance(data, list),
                "row_count": len(data),
                "total_available": len(data),
                "field_names": [str(f) for f in fields],
                "date_span": "",
                "schema_notes": f"SEC exchange ticker rows={len(data)}",
            }

        if parser_name == "sec_xbrl_frame":
            obj = json.loads(text)
            data = obj.get("data", [])
            fields = sorted(data[0].keys()) if data and isinstance(data[0], dict) else []
            return {
                "parse_ok": isinstance(data, list) and len(data) > 0,
                "row_count": len(data),
                "total_available": len(data),
                "field_names": fields,
                "date_span": str(obj.get("ccp", "")),
                "schema_notes": f"taxonomy={obj.get('taxonomy')}; tag={obj.get('tag')}; uom={obj.get('uom')}; pts={obj.get('pts')}",
            }

        if parser_name == "json_array":
            arr = json.loads(text)
            if not isinstance(arr, list):
                return {"parse_ok": False, "row_count": 0, "total_available": 0, "field_names": [], "date_span": "", "schema_notes": f"expected list, got {type(arr).__name__}"}
            fields = list(arr[0].keys()) if arr and isinstance(arr[0], dict) else []
            return {
                "parse_ok": True,
                "row_count": len(arr),
                "total_available": len(arr),
                "field_names": [str(f) for f in fields],
                "date_span": "",
                "schema_notes": f"JSON array rows={len(arr)}",
            }

        if parser_name == "openfigi_mapping":
            arr = json.loads(text)
            first = arr[0] if isinstance(arr, list) and arr else {}
            matches = first.get("data", []) if isinstance(first, dict) else []
            fields = sorted(matches[0].keys()) if matches and isinstance(matches[0], dict) else []
            return {
                "parse_ok": isinstance(arr, list) and len(matches) > 0,
                "row_count": len(matches),
                "total_available": len(matches),
                "field_names": fields,
                "date_span": "",
                "schema_notes": f"matches_for_SPY={len(matches)}",
            }

        if parser_name == "gleif_lei":
            obj = json.loads(text)
            data = obj.get("data", [])
            total = int(obj.get("meta", {}).get("pagination", {}).get("total", len(data)))
            attr_fields = sorted(data[0].get("attributes", {}).keys()) if data and isinstance(data[0], dict) else []
            return {
                "parse_ok": isinstance(data, list) and len(data) > 0,
                "row_count": len(data),
                "total_available": total,
                "field_names": attr_fields,
                "date_span": "",
                "schema_notes": f"GLEIF total_leis={total}",
            }

        if parser_name == "csv_table":
            rows = list(csv.reader(io.StringIO(text)))
            header = rows[0] if rows else []
            data_rows = max(0, len(rows) - 1)
            return {
                "parse_ok": len(header) > 0 and data_rows > 0,
                "row_count": data_rows,
                "total_available": data_rows,
                "field_names": [c.strip() for c in header[:20]],
                "date_span": "",
                "schema_notes": f"csv_cols={len(header)}; csv_rows={data_rows}",
            }

        if parser_name == "treasury_fiscal":
            obj = json.loads(text)
            data = obj.get("data", [])
            meta = obj.get("meta", {})
            total = int(meta.get("total-count", len(data)))
            fields = sorted(data[0].keys()) if data and isinstance(data[0], dict) else []
            return {
                "parse_ok": isinstance(data, list) and len(data) > 0,
                "row_count": len(data),
                "total_available": total,
                "field_names": fields,
                "date_span": "",
                "schema_notes": f"total_records={total}",
            }

        if parser_name == "bls_json":
            obj = json.loads(text)
            series_list = obj.get("Results", {}).get("series", [])
            obs = series_list[0].get("data", []) if series_list else []
            fields = sorted(obs[0].keys()) if obs and isinstance(obs[0], dict) else []
            return {
                "parse_ok": obj.get("status") == "REQUEST_SUCCEEDED" and len(obs) > 0,
                "row_count": len(obs),
                "total_available": len(obs),
                "field_names": fields,
                "date_span": "2024",
                "schema_notes": f"bls_status={obj.get('status')}; obs={len(obs)}",
            }

        if parser_name == "bea_datasets":
            obj = json.loads(text)
            ds = obj.get("BEAAPI", {}).get("Results", {}).get("Dataset", [])
            names = [str(d.get("DatasetName", "")) for d in ds if isinstance(d, dict)]
            fields = sorted(ds[0].keys()) if ds and isinstance(ds[0], dict) else []
            return {
                "parse_ok": len(names) > 0,
                "row_count": len(names),
                "total_available": len(names),
                "field_names": fields,
                "date_span": "",
                "schema_notes": f"datasets={','.join(names)}",
            }

        if parser_name == "sdmx_xml_or_json":
            if text.startswith("{"):
                obj = json.loads(text)
                dfs = obj.get("data", {}).get("dataflows", [])
                fields = sorted(dfs[0].keys()) if dfs and isinstance(dfs[0], dict) else list(obj.keys())
                return {
                    "parse_ok": len(dfs) > 0,
                    "row_count": len(dfs),
                    "total_available": len(dfs),
                    "field_names": fields,
                    "date_span": "",
                    "schema_notes": f"sdmx_json_dataflows={len(dfs)}",
                }
            root = ET.fromstring(text)
            dfs = [el for el in root.iter() if el.tag.endswith("Dataflow")]
            sample_ids = [df.attrib.get("id", "") for df in dfs[:10]]
            return {
                "parse_ok": len(dfs) > 0,
                "row_count": len(dfs),
                "total_available": len(dfs),
                "field_names": ["agencyID", "id", "version", "Name"],
                "date_span": "",
                "schema_notes": f"sdmx_xml_dataflows={len(dfs)}; sample={','.join(sample_ids)}",
            }

        if parser_name == "eurostat_jsonstat":
            obj = json.loads(text)
            dims = list(obj.get("id", []))
            vals = obj.get("value", {})
            return {
                "parse_ok": len(dims) > 0 and len(vals) > 0,
                "row_count": len(vals),
                "total_available": len(vals),
                "field_names": [str(d) for d in dims],
                "date_span": str(obj.get("updated", "")),
                "schema_notes": f"label={obj.get('label', '')}; obs={len(vals)}",
            }

        if parser_name == "world_bank_v2":
            arr = json.loads(text)
            meta = arr[0] if isinstance(arr, list) and len(arr) >= 2 and isinstance(arr[0], dict) else {}
            rows = arr[1] if isinstance(arr, list) and len(arr) >= 2 and isinstance(arr[1], list) else []
            fields = sorted(rows[0].keys()) if rows and isinstance(rows[0], dict) else []
            total = int(meta.get("total", len(rows)))
            return {
                "parse_ok": len(rows) > 0,
                "row_count": len(rows),
                "total_available": total,
                "field_names": fields,
                "date_span": str(meta.get("lastupdated", "")),
                "schema_notes": f"total_obs={total}; lastupdated={meta.get('lastupdated', '')}",
            }

        if parser_name == "imf_datamapper":
            obj = json.loads(text)
            values = obj.get("values", {})
            ind_key = next(iter(values.keys()), "")
            country_map = values.get(ind_key, {}) if ind_key else {}
            usa_map = country_map.get("USA", {}) if isinstance(country_map, dict) else {}
            return {
                "parse_ok": len(usa_map) > 0,
                "row_count": len(usa_map),
                "total_available": len(usa_map),
                "field_names": sorted(usa_map.keys()),
                "date_span": f"{min(usa_map.keys())}..{max(usa_map.keys())}" if usa_map else "",
                "schema_notes": f"indicator={ind_key}; periods={len(usa_map)}",
            }

        if parser_name == "dbnomics_providers":
            obj = json.loads(text)
            docs = obj.get("providers", {}).get("docs", [])
            fields = sorted(docs[0].keys()) if docs and isinstance(docs[0], dict) else []
            return {
                "parse_ok": len(docs) > 0,
                "row_count": len(docs),
                "total_available": len(docs),
                "field_names": fields,
                "date_span": "",
                "schema_notes": f"dbnomics_live_provider_count={len(docs)}",
            }

        return {"parse_ok": False, "row_count": 0, "total_available": 0, "field_names": [], "date_span": "", "schema_notes": f"unknown parser {parser_name}"}
    except Exception as exc:
        return {"parse_ok": False, "row_count": 0, "total_available": 0, "field_names": [], "date_span": "", "schema_notes": f"parse_error={type(exc).__name__}: {exc}"}
