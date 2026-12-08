import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
import calendar
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
import os
import re

# ==========================================
# 0. 页面基础设置与 顶级 SaaS 视觉风格注入
# ==========================================
st.set_page_config(page_title="ES 业务全局看板", page_icon="✨", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');
    @import url('https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css');
    
    html, body, [class*="css"] { font-family: 'Poppins', 'Segoe UI', sans-serif !important; color: #2D235C !important; }
    [data-testid="stAppViewContainer"], .stApp { background-color: #F1F5F9 !important; }
    [data-testid="stHeader"] { background-color: transparent !important; }

    .soft-card {
        background-color: #ffffff; border: 1px solid #E2E8F0; border-radius: 28px; padding: 30px;
        box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.08), 0 4px 10px -2px rgba(15, 23, 42, 0.04);
        margin-bottom: 24px; transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    .soft-card:hover { transform: translateY(-4px); box-shadow: 0 20px 40px -10px rgba(15, 23, 42, 0.12), 0 10px 15px -5px rgba(15, 23, 42, 0.08); }
    
    .welcome-banner {
        background: linear-gradient(135deg, #FFB000 0%, #FF9000 100%); border-radius: 28px; padding: 32px 40px; color: white; margin-bottom: 30px; box-shadow: 0 16px 32px -10px rgba(255, 160, 0, 0.4); position: relative; overflow: hidden;
    }
    .welcome-banner h1 { color: white !important; font-size: 36px; font-weight: 800; margin: 0 0 8px 0; }
    .welcome-banner p { color: rgba(255,255,255,0.9) !important; font-size: 16px; margin: 0; }
    
    .progress-track { background-color: #F0F1F6; border-radius: 999px; height: 18px; width: 100%; position: relative; }
    .progress-fill-red { background: linear-gradient(90deg, #FF8491 0%, #FF6475 100%); height: 100%; border-radius: 999px; transition: width 0.8s ease; box-shadow: 0 6px 16px -4px rgba(255, 100, 117, 0.6); }
    .progress-fill-blue { background: linear-gradient(90deg, #6BE1F0 0%, #42D2E6 100%); height: 100%; border-radius: 999px; transition: width 0.8s ease; box-shadow: 0 6px 16px -4px rgba(66, 210, 230, 0.6); }
    .progress-fill-purple { background: linear-gradient(90deg, #9F7AEA 0%, #7C3AED 100%); height: 100%; border-radius: 999px; transition: width 0.8s ease; box-shadow: 0 6px 16px -4px rgba(124, 58, 237, 0.5); }
    .progress-fill-orange { background: linear-gradient(90deg, #FFC947 0%, #FFB000 100%); height: 100%; border-radius: 999px; transition: width 0.8s ease; box-shadow: 0 6px 16px -4px rgba(255, 176, 0, 0.5); }
    .rocket-icon { position: absolute; right: -12px; top: -6px; font-size: 22px; filter: drop-shadow(0 4px 6px rgba(0,0,0,0.15)); }
    
    .icon-square { display: inline-flex; align-items: center; justify-content: center; width: 48px; height: 48px; border-radius: 16px; margin-right: 16px; font-size: 22px; }
    .icon-small { width: 36px; height: 36px; border-radius: 12px; margin-right: 12px; font-size: 16px; }
    
    .bg-red { background-color: #FFF0F2; color: #FF6475; }
    .bg-blue { background-color: #E8F9FB; color: #42D2E6; }
    .bg-purple { background-color: #F1F0F7; color: #2D235C; }
    .bg-orange { background-color: #FFF6E5; color: #FFB000; }
    .bg-gray { background-color: #F6F8FA; color: #8E8CA7; }
    .bg-green { background-color: #F0FDF4; color: #22C55E; }
    
    .flex-center { display: flex; align-items: center; }

    div[data-testid="stButton"] button { background-color: #ffffff; border: 2px solid #F0F1F6; border-radius: 20px; color: #2D235C; font-weight: 600; padding: 6px 24px; box-shadow: 0 4px 10px rgba(45, 35, 92, 0.03); transition: all 0.3s ease; }
    div[data-testid="stButton"] button:hover { transform: scale(1.03); background-color: #2D235C; border-color: #2D235C; box-shadow: 0 10px 20px -6px rgba(45, 35, 92, 0.4); color: #ffffff; }
    
    .text-main { color: #2D235C !important; }
    .text-muted { color: #8E8CA7 !important; }
    
    .funnel-item { flex: 1; border-right: 2px solid #F0F1F6; padding-left: 20px; }
    .funnel-item:last-child { border-right: none; }
    .funnel-title { color: #8E8CA7; font-size: 13px; font-weight:500; margin: 0 0 8px 0; display: flex; align-items: center; }
    .funnel-dot { font-size: 10px; margin-right: 8px; }
    .funnel-value { color: #2D235C; font-size: 32px; font-weight: 700; margin: 0; display: flex; align-items: baseline;}
    
    .inner-box { padding: 20px 24px; border-radius: 20px; flex: 1; margin-right: 16px; }
    .inner-box:last-child { margin-right: 0; }
    .box-deep { background-color: #2D235C; border: none; color: white;}
    .box-light { background-color: #ffffff; border: 2px solid #F0F1F6; }
    .box-label { font-size: 13px; margin: 0 0 12px 0; display: flex; align-items: center; font-weight:500;}
    .box-value-dark { font-size: 30px; font-weight: 700; color: #2D235C; margin: 0; display: flex; align-items: baseline; justify-content: flex-start; } 
    .box-value-white { font-size: 30px; font-weight: 700; color: #ffffff; margin: 0; }
    .compare-date-str { font-size: 12px; color: #8E8CA7; font-weight: normal; margin-left: 8px; }

    .target-pill-bar {
        display: flex; flex-wrap: wrap; gap: 12px; margin: 12px 0 22px 0;
    }
    .target-pill {
        background-color: #ffffff; border: 1px solid #E2E8F0; border-radius: 16px;
        padding: 10px 18px; font-size: 13px; font-weight: 600; color: #475569;
        box-shadow: 0 4px 10px rgba(15, 23, 42, 0.04); display: inline-flex; align-items: center; gap: 8px;
    }
    .target-pill strong { color: #2D235C; font-size: 14px; }
    .source-tag {
        font-size: 11px; font-weight: 600; padding: 2px 8px; border-radius: 999px;
    }
    .source-sheet { background: #F0FDF4; color: #16A34A; }
    .source-fallback { background: #FFF6E5; color: #D97706; }
    .source-override { background: #F1F0F7; color: #7C3AED; }
    .source-none { background: #F1F5F9; color: #64748B; }
    
    .wk-table { width: 100%; border-collapse: collapse; font-family: 'Poppins', 'Segoe UI', sans-serif; background: #fff; border-radius: 12px; overflow: hidden; }
    .wk-table th { background-color: #F8FAFC; padding: 14px 16px; border: 1px solid #E2E8F0; text-align: center; color: #475569; font-weight: 600; font-size: 14px; }
    .wk-table td { padding: 14px 16px; border: 1px solid #E2E8F0; text-align: center; color: #1E293B; font-weight: 500; font-size: 14px; transition: background 0.2s; }
    .wk-table tr:hover td { background-color: #F8FAFC; }
    .wk-table td:first-child { text-align: left; color: #475569; font-weight: 600; background-color: #FAFAFA; width: 25%; }
    .text-green { color: #22C55E !important; }
    .text-red { color: #FF6475 !important; }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 🔐 0.1 SaaS 级密码保护模块
# ==========================================
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False

if not st.session_state["authenticated"]:
    _, col_login, _ = st.columns([1.5, 2, 1.5])
    with col_login:
        st.markdown('<div class="soft-card" style="text-align: center; margin-top: 100px;">', unsafe_allow_html=True)
        st.markdown('<div class="icon-square bg-purple" style="margin: 0 auto 16px auto;"><i class="fa-solid fa-lock"></i></div>', unsafe_allow_html=True)
        st.markdown('<h3 class="text-main" style="margin-top: 0;">Restricted Access</h3>', unsafe_allow_html=True)
        st.caption("Please enter the passkey to access the ES Global Dashboard.")
        
        pwd = st.text_input("Passkey", type="password", label_visibility="collapsed", placeholder="Enter Passkey...")
        
        if st.button("Unlock Dashboard", use_container_width=True):
            if pwd == "callie":
                st.session_state["authenticated"] = True
                st.rerun() 
            else:
                st.error("🔒 Incorrect passkey. Please try again.")
        st.markdown('</div>', unsafe_allow_html=True)
    st.stop()

# ==========================================
# 0.2 目标规则与本地兜底配置
# ==========================================
GEO_START_MONTH = "2026-11"

FALLBACK_MONTHLY_TARGETS = {
    "2026-10": {"sales": 3700.0, "traffic": 7000, "geo_sales": 0.0,    "ai_traffic": 0},
    "2026-11": {"sales": 6500.0, "traffic": 8500, "geo_sales": 1200.0, "ai_traffic": 800},
    "_default": {"sales": 0.0,   "traffic": 0,    "geo_sales": 0.0,    "ai_traffic": 0},
}

# ==========================================
# 1. 核心数据统一抓取区
# ==========================================
sheet_url = "https://docs.google.com/spreadsheets/d/e/2PACX-1vT4KTuYQtC6xsRIwgWLDK9aJUhqmKDmUg4XmMxbsKadyj4QSRM9GNvDjyYz7z8vzKj8nohA7a8ukiLz/pub?gid=0&single=true&output=csv"
GSC_CSV_URL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vTzi-PSTqsbOE_3GmT9xOU-2UNiXhlUYeW118jPq4pFBY3arsMbVtIr1BAMbv5qYL3BFmKqzcb5vBAO/pub?gid=0&single=true&output=csv"
SUPERSET_CSV_URL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vTzi-PSTqsbOE_3GmT9xOU-2UNiXhlUYeW118jPq4pFBY3arsMbVtIr1BAMbv5qYL3BFmKqzcb5vBAO/pub?gid=1272454464&single=true&output=csv"
AI_CSV_URL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vTzi-PSTqsbOE_3GmT9xOU-2UNiXhlUYeW118jPq4pFBY3arsMbVtIr1BAMbv5qYL3BFmKqzcb5vBAO/pub?gid=779297131&single=true&output=csv"

TARGET_SALES_GEO_URL  = "https://docs.google.com/spreadsheets/d/e/2PACX-1vT4KTuYQtC6xsRIwgWLDK9aJUhqmKDmUg4XmMxbsKadyj4QSRM9GNvDjyYz7z8vzKj8nohA7a8ukiLz/pub?gid=1053374360&single=true&output=csv"
TARGET_TRAFFIC_URL    = "https://docs.google.com/spreadsheets/d/e/2PACX-1vT4KTuYQtC6xsRIwgWLDK9aJUhqmKDmUg4XmMxbsKadyj4QSRM9GNvDjyYz7z8vzKj8nohA7a8ukiLz/pub?gid=1412442572&single=true&output=csv"
TARGET_AI_TRAFFIC_URL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vT4KTuYQtC6xsRIwgWLDK9aJUhqmKDmUg4XmMxbsKadyj4QSRM9GNvDjyYz7z8vzKj8nohA7a8ukiLz/pub?gid=1422984365&single=true&output=csv"

def hex_to_rgba(hex_color, alpha=0.1):
    hex_color = hex_color.lstrip('#')
    r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    return f'rgba({r}, {g}, {b}, {alpha})'

def ensure_csv_url(url):
    clean = url.replace("/pubhtml", "/pub")
    if "output=csv" not in clean:
        sep = "&" if "?" in clean else "?"
        clean = f"{clean}{sep}output=csv"
    return f"{clean}&_t={int(datetime.now().timestamp())}"

def shift_months(d, months):
    """自然月精准位移：若目标月天数不足（如 2 月 28/29 日），自动截断至该月最后一天"""
    total_months = (d.year * 12 + (d.month - 1)) + months
    new_year = total_months // 12
    new_month = (total_months % 12) + 1
    new_day = min(d.day, calendar.monthrange(new_year, new_month)[1])
    return date(new_year, new_month, new_day)

def parse_clean_number(val):
    if pd.isna(val):
        return None
    s = str(val).strip()
    if s == '' or s.lower() in ['nan', 'none', '-', '--', '#n/a', '#div/0!', '#value!', '#ref!']:
        return None
    s = re.sub(r'[$€£¥,\s%]', '', s)
    try:
        return float(s)
    except:
        return None

def parse_daily_ym(val):
    """解析逐日日期单元格（如 2026/10/31 或 2026-10-31）并返回 YYYY-MM"""
    if pd.isna(val):
        return None
    s = str(val).strip()
    m = re.match(r'^(20\d{2})[-/.年](\d{1,2})[-/.月](\d{1,2})', s)
    if m:
        yr, mo, dy = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if 1 <= mo <= 12 and 1 <= dy <= 31:
            return f"{yr:04d}-{mo:02d}"
    return None

def parse_sales_geo_target_csv(url):
    targets, actuals = {}, {}
    status = {"ok": False, "rows_matched": 0, "error": None, "sample_headers": []}
    try:
        df = pd.read_csv(ensure_csv_url(url), header=None)
        if df.empty:
            status["error"] = "CSV 内容为空"
            return targets, actuals, status

        for r_i in range(min(2, len(df))):
            row_prev = [
                f"{chr(65+c) if c < 26 else c}:{str(df.iloc[r_i, c]).strip()}"
                for c in range(min(18, df.shape[1]))
                if pd.notna(df.iloc[r_i, c]) and str(df.iloc[r_i, c]).strip() != ''
            ]
            if row_prev:
                status["sample_headers"].append(" | ".join(row_prev[:10]))

        es_seo_col = 3
        es_geo_col = 15 if df.shape[1] > 15 else None

        for r_i in range(min(5, len(df))):
            for c_i in range(min(11, df.shape[1])):
                if str(df.iloc[r_i, c_i]).strip().upper() == 'ES':
                    es_seo_col = c_i
                    break
            if df.shape[1] > 12:
                for c_i in range(12, df.shape[1]):
                    if str(df.iloc[r_i, c_i]).strip().upper() == 'ES':
                        es_geo_col = c_i
                        break

        def scan_block(label_col, val_col, field_key, min_target_ym=None):
            matched = 0
            cur_ym = None
            cur_year = None
            for r_i in range(len(df)):
                raw_lbl = df.iloc[r_i, label_col] if label_col < df.shape[1] else None
                if pd.isna(raw_lbl):
                    continue
                lbl = str(raw_lbl).strip()
                if not lbl or lbl.lower() == 'nan':
                    continue

                ym = parse_daily_ym(lbl)
                if ym:
                    cur_ym = ym
                    cur_year = int(ym[:4])
                    continue

                m_yr = re.search(r'(20\d{2})\s*年?', lbl)
                if m_yr and ('目标' not in lbl) and ('总计' not in lbl):
                    cur_year = int(m_yr.group(1))
                    continue

                if cur_ym is None and cur_year is not None:
                    m_mo = re.search(r'(\d{1,2})\s*月', lbl)
                    if m_mo and '目标' in lbl:
                        cur_ym = f"{cur_year:04d}-{int(m_mo.group(1)):02d}"

                if not cur_ym or val_col is None or val_col >= df.shape[1]:
                    continue

                if '分站点目标' in lbl or (lbl.endswith('目标') and '总目标' not in lbl):
                    num = parse_clean_number(df.iloc[r_i, val_col])
                    if num is not None:
                        if min_target_ym is None or cur_ym >= min_target_ym:
                            targets.setdefault(cur_ym, {})[field_key] = num
                            matched += 1
                elif lbl == '总计' or ('总计' in lbl and '目标' not in lbl):
                    num = parse_clean_number(df.iloc[r_i, val_col])
                    if num is not None:
                        actuals.setdefault(cur_ym, {})[field_key] = num
            return matched

        seo_matched = scan_block(0, es_seo_col, "sales", min_target_ym=None)

        geo_matched = 0
        if es_geo_col is not None and es_geo_col < df.shape[1]:
            geo_label_col = None
            candidate_cols = [c for c in [es_geo_col - 3, 12, 11, 13] if 11 <= c < es_geo_col]
            for c_i in candidate_cols:
                col_texts = df.iloc[:, c_i].dropna().astype(str)
                if col_texts.str.contains('分站点目标|总计', regex=True).any():
                    geo_label_col = c_i
                    break
            if geo_label_col is not None:
                geo_matched = scan_block(geo_label_col, es_geo_col, "geo_sales", min_target_ym=GEO_START_MONTH)
            else:
                geo_matched = scan_block(0, es_geo_col, "geo_sales", min_target_ym=GEO_START_MONTH)

        status["rows_matched"] = seo_matched + geo_matched
        status["ok"] = True
    except Exception as e:
        status["error"] = str(e)
    return targets, actuals, status

def parse_monthly_block_target_csv(url, field_key, default_year, today_date, min_target_ym=None):
    targets, actuals = {}, {}
    status = {"ok": False, "rows_matched": 0, "error": None, "sample_headers": []}
    try:
        df = pd.read_csv(ensure_csv_url(url), header=None)
        if df.empty:
            status["error"] = "CSV 内容为空"
            return targets, actuals, status

        for r_i in range(min(3, len(df))):
            row_prev = [
                f"{chr(65+c) if c < 26 else c}:{str(df.iloc[r_i, c]).strip()}"
                for c in range(min(11, df.shape[1]))
                if pd.notna(df.iloc[r_i, c]) and str(df.iloc[r_i, c]).strip() != ''
            ]
            if row_prev:
                status["sample_headers"].append(" | ".join(row_prev[:8]))

        es_col = 3
        cur_year = default_year
        prev_mo = None
        has_explicit_year = False

        for r_i in range(len(df)):
            row = df.iloc[r_i]
            row_cells = [str(x).strip() for x in row.values if pd.notna(x) and str(x).strip() != '']
            if not row_cells:
                continue

            upper_row = [str(x).strip().upper() if pd.notna(x) else '' for x in row.values]
            if 'ES' in upper_row and ('DE' in upper_row or 'FR' in upper_row or '总计' in upper_row):
                es_col = upper_row.index('ES')
                continue

            row_joined = " ".join(row_cells)
            lbl = str(row.iloc[0]).strip() if pd.notna(row.iloc[0]) else ''
            if not any(k in lbl for k in ['目标', '实际', '完成']):
                m_yr_title = re.search(r'(20\d{2})\s*年?', row_joined)
                if m_yr_title:
                    cur_year = int(m_yr_title.group(1))
                    prev_mo = None
                    has_explicit_year = True
                continue

            if '率' in lbl:
                continue

            m_full = re.search(r'(20\d{2})\s*[-/.年]\s*(\d{1,2})', lbl)
            m_mo_only = re.search(r'(\d{1,2})\s*月', lbl)

            if m_full:
                yr = int(m_full.group(1))
                mo = int(m_full.group(2))
                cur_year = yr
                has_explicit_year = True
            elif m_mo_only:
                mo = int(m_mo_only.group(1))
                if not (1 <= mo <= 12):
                    continue
                if prev_mo is None:
                    if (not has_explicit_year) and mo > today_date.month + 1 and cur_year == today_date.year:
                        cur_year -= 1
                elif mo > prev_mo:
                    cur_year -= 1
                yr = cur_year
            else:
                continue

            if not (1 <= mo <= 12) or es_col >= df.shape[1]:
                continue

            prev_mo = mo
            ym = f"{yr:04d}-{mo:02d}"
            num = parse_clean_number(row.iloc[es_col])
            if num is None:
                continue

            if '实际' in lbl or ('完成' in lbl and '目标' not in lbl):
                actuals.setdefault(ym, {})[field_key] = num
            elif '目标' in lbl:
                if min_target_ym is None or ym >= min_target_ym:
                    targets.setdefault(ym, {})[field_key] = num
                    status["rows_matched"] += 1

        status["ok"] = True
    except Exception as e:
        status["error"] = str(e)
    return targets, actuals, status

@st.cache_data(ttl=600)
def load_all_targets(sales_geo_url, traffic_url, ai_traffic_url, default_year, today_date):
    merged_targets = {}
    merged_actuals = {}
    statuses = {}

    def merge_into(dst, src):
        for ym, vals in src.items():
            dst.setdefault(ym, {}).update(vals)

    t1, a1, s1 = parse_sales_geo_target_csv(sales_geo_url)
    merge_into(merged_targets, t1)
    merge_into(merged_actuals, a1)
    statuses["sales_geo"] = s1

    t2, a2, s2 = parse_monthly_block_target_csv(traffic_url, "traffic", default_year, today_date, min_target_ym=None)
    merge_into(merged_targets, t2)
    merge_into(merged_actuals, a2)
    statuses["traffic"] = s2

    t3, a3, s3 = parse_monthly_block_target_csv(ai_traffic_url, "ai_traffic", default_year, today_date, min_target_ym=GEO_START_MONTH)
    merge_into(merged_targets, t3)
    merge_into(merged_actuals, a3)
    statuses["ai_traffic"] = s3

    return merged_targets, merged_actuals, statuses

@st.cache_data(ttl=600)
def load_and_clean_data(url):
    bust_url = f"{url}&_t={int(datetime.now().timestamp())}"
    df_raw = pd.read_csv(bust_url, header=None)

    def is_date_header(row):
        cnt = 0
        for val in row.iloc[1:10]:
            if pd.notna(val):
                s = str(val).strip()
                if ('-' in s or '/' in s) and len(s) >= 6:
                    try:
                        pd.to_datetime(s)
                        cnt += 1
                    except:
                        pass
        return cnt >= 3

    header_rows = [i for i in range(len(df_raw)) if is_date_header(df_raw.iloc[i])]

    es_header_idx = None
    for idx in header_rows:
        candidates = [str(df_raw.iloc[idx, 0]).strip().lower()]
        if idx > 0:
            candidates.append(str(df_raw.iloc[idx - 1, 0]).strip().lower())
        if any(re.search(r'(^|[^a-z])es([^a-z]|$)', txt) or '西班牙' in txt for txt in candidates):
            es_header_idx = idx
            break

    if es_header_idx is not None:
        next_headers = [h for h in header_rows if h > es_header_idx]
        end_idx = next_headers[0] if next_headers else len(df_raw)
        raw_columns = list(df_raw.iloc[es_header_idx])
        df_es = df_raw.iloc[es_header_idx + 1 : end_idx].copy()
    else:
        raw_columns = list(df_raw.iloc[44])
        df_es = df_raw.iloc[45:64].copy()

    clean_columns = []
    for i, col in enumerate(raw_columns):
        if i == 0: clean_columns.append("Metric")
        else:
            col_str = str(col)
            if pd.isna(col) or col_str.lower() == 'nan': clean_columns.append(f"空列_{i}")
            elif col_str in clean_columns: clean_columns.append(f"{col_str}_重复_{i}")
            else: clean_columns.append(col_str)
                
    df_es.columns = clean_columns
    df_es.reset_index(drop=True, inplace=True)
    df_es['Metric'] = df_es['Metric'].astype(str).str.strip()
    df_es['Metric_Norm'] = df_es['Metric'].str.replace(r'\s+', '', regex=True).str.lower()
    df_es = df_es[df_es['Metric'].notna()]
    df_es = df_es[df_es['Metric'] != '']
    df_es = df_es[df_es['Metric'].str.lower() != 'nan']
    
    cols_to_keep = [c for c in df_es.columns if "空列_" not in c]
    return df_es[cols_to_keep]

@st.cache_data(ttl=600)
def load_gsc_data(url):
    bust_url = f"{url}&_t={int(datetime.now().timestamp())}"
    df_raw = pd.read_csv(bust_url, header=None)
    
    row0 = df_raw.iloc[0].replace(r'^\s*$', pd.NA, regex=True).ffill()
    row1 = df_raw.iloc[1] 
    
    clean_cols = []
    for cat, sub in zip(row0, row1):
        cat_str = str(cat).strip()
        sub_str = str(sub).strip()
        if sub_str.lower() in ['date', '时间', '日期']: clean_cols.append('Date')
        elif pd.notna(sub) and sub_str.lower() != 'nan': clean_cols.append(f"{cat_str} - {sub_str}")
        else: clean_cols.append("DropMe")
            
    df_gsc = df_raw.iloc[2:].copy()
    df_gsc.columns = clean_cols
    df_gsc = df_gsc.loc[:, ~df_gsc.columns.str.contains('DropMe')]
    df_gsc = df_gsc.dropna(subset=['Date'])
    
    df_gsc['Date'] = pd.to_datetime(df_gsc['Date']).dt.date
    for col in df_gsc.columns:
        if col != 'Date':
            df_gsc[col] = df_gsc[col].astype(str).str.replace('%', '', regex=False).str.replace(',', '', regex=False)
            df_gsc[col] = pd.to_numeric(df_gsc[col], errors='coerce').fillna(0)
            
    return df_gsc.sort_values('Date').reset_index(drop=True)

@st.cache_data(ttl=600)
def load_superset_data(url):
    bust_url = f"{url}&_t={int(datetime.now().timestamp())}"
    df_super = pd.read_csv(bust_url)
    df_super = df_super.dropna(subset=['时间']) 
    
    def parse_start_date(date_str):
        try: return pd.to_datetime(str(date_str).split('-')[0].strip()).date()
        except: return pd.to_datetime('1900-01-01').date()
        
    df_super['_Sort_Date'] = df_super['时间'].apply(parse_start_date)
    
    for col in df_super.columns:
        if col not in ['时间', '_Sort_Date']:
            df_super[col] = df_super[col].astype(str).str.replace('%', '', regex=False).str.replace('$', '', regex=False).str.replace(',', '', regex=False)
            df_super[col] = pd.to_numeric(df_super[col], errors='coerce').fillna(0)
            
    return df_super.sort_values('_Sort_Date').reset_index(drop=True)

# 💡 核心升级：兼容双行表头（类 GSC）与单行表头，统一解析展示 / 点击 / CTR
@st.cache_data(ttl=600)
def load_ai_data(url):
    bust_url = f"{url}&_t={int(datetime.now().timestamp())}"
    df_raw = pd.read_csv(bust_url, header=None)
    if df_raw.empty:
        return pd.DataFrame()

    def classify_ai_submetric(sub_str):
        low = str(sub_str).strip().lower()
        if 'ctr' in low or '点击率' in low:
            return 'CTR'
        if 'click' in low or '点击' in low:
            return 'Clicks'
        if 'impression' in low or '展示' in low or '曝光' in low:
            return 'Impressions'
        return str(sub_str).strip()

    def split_single_row_ai_col(col_name):
        s = str(col_name).strip()
        low = s.lower()
        if 'ctr' in low or '点击率' in low:
            metric = 'CTR'
            dim = re.sub(r'[\s\-_—:：]*[（(]?\s*(点击率|ctr)\s*[）)]?\s*$', '', s, flags=re.IGNORECASE).strip()
        elif 'click' in low or '点击' in low:
            metric = 'Clicks'
            dim = re.sub(r'[\s\-_—:：]*[（(]?\s*(点击次数|点击量|点击|clicks?)\s*[）)]?\s*$', '', s, flags=re.IGNORECASE).strip()
        elif 'impression' in low or '展示' in low or '曝光' in low:
            metric = 'Impressions'
            dim = re.sub(r'[\s\-_—:：]*[（(]?\s*(展示次数|展示量|展示|曝光量|曝光|impressions?)\s*[）)]?\s*$', '', s, flags=re.IGNORECASE).strip()
        else:
            metric = 'Impressions'
            dim = s
        dim = dim.strip(' -_—:：') or s
        return f"{dim} - {metric}"

    is_two_row_header = False
    if len(df_raw) > 1:
        r1_first = str(df_raw.iloc[1, 0]).strip() if pd.notna(df_raw.iloc[1, 0]) else ""
        r1_first_is_date = bool(re.match(r'^(20\d{2}[-/.年]\d{1,2}[-/.月]\d{1,2}|\d{1,2}[-/]\d{1,2}[-/]20\d{2})', r1_first))
        second_row_str = " ".join([str(x) for x in df_raw.iloc[1].values if pd.notna(x)]).lower()
        if (not r1_first_is_date) and any(k in second_row_str for k in ['date', '时间', '日期', 'clicks', 'impressions', 'ctr', '点击', '展示', '曝光', '点击率']):
            is_two_row_header = True

    if is_two_row_header:
        row0 = df_raw.iloc[0].replace(r'^\s*$', pd.NA, regex=True).ffill()
        row1 = df_raw.iloc[1]
        clean_cols = []
        for idx, (cat, sub) in enumerate(zip(row0, row1)):
            cat_str = "" if pd.isna(cat) else str(cat).strip()
            sub_str = "" if pd.isna(sub) else str(sub).strip()
            if sub_str.lower() in ['date', '时间', '日期'] or (cat_str.lower() in ['date', '时间', '日期'] and sub_str == ''):
                clean_cols.append('Date')
            elif sub_str != '' and sub_str.lower() != 'nan' and cat_str != '' and cat_str.lower() != 'nan':
                std_sub = classify_ai_submetric(sub_str)
                clean_cols.append(f"{cat_str} - {std_sub}")
            else:
                clean_cols.append(f"DropMe_{idx}")

        df_ai = df_raw.iloc[2:].copy()
        df_ai.columns = clean_cols
        df_ai = df_ai.loc[:, ~df_ai.columns.str.startswith('DropMe_')]
    else:
        df_ai = pd.read_csv(bust_url)
        new_cols = []
        for idx, col in enumerate(df_ai.columns):
            c_str = str(col).strip()
            if c_str.lower() in ['date', '时间', '日期']:
                new_cols.append('Date')
            elif c_str.lower().startswith('unnamed:'):
                new_cols.append(f"DropMe_{idx}")
            else:
                new_cols.append(split_single_row_ai_col(c_str))
        df_ai.columns = new_cols
        df_ai = df_ai.loc[:, ~df_ai.columns.str.startswith('DropMe_')]

    # 列名去重保护
    dedup_cols = []
    seen = {}
    for c in df_ai.columns:
        if c in seen:
            seen[c] += 1
            dedup_cols.append(f"{c}_{seen[c]}")
        else:
            seen[c] = 0
            dedup_cols.append(c)
    df_ai.columns = dedup_cols

    if 'Date' in df_ai.columns:
        df_ai['Date'] = df_ai['Date'].astype(str).apply(lambda x: str(x).split('-')[0].strip() if '-' in str(x) and len(str(x)) > 15 else str(x))
        df_ai['Date'] = pd.to_datetime(df_ai['Date'], errors='coerce').dt.date
        df_ai = df_ai.dropna(subset=['Date'])
        
    for col in df_ai.columns:
        if col != 'Date':
            raw_str = df_ai[col].astype(str)
            has_pct = raw_str.str.contains('%', na=False).any()
            cleaned = raw_str.str.replace('%', '', regex=False).str.replace('$', '', regex=False).str.replace(',', '', regex=False)
            num_series = pd.to_numeric(cleaned, errors='coerce').fillna(0)
            # 若表内 CTR 为小数形式（如 0.015）且无 %，自动换算为百分比数值
            if col.endswith(' - CTR') and (not has_pct) and (num_series.max() > 0) and (num_series.max() <= 1):
                num_series = num_series * 100
            df_ai[col] = num_series
            
    return df_ai.sort_values('Date').reset_index(drop=True)

def norm_cat(s):
    return str(s).lower().replace(" ", "").replace("（", "(").replace("）", ")").strip()

try:
    with st.spinner('🚀 同步大盘、月度目标、GSC 与 AI 监控数据引擎中...'):
        today = datetime.now().date()
        current_year, current_month = today.year, today.month
        t_minus_2 = today - timedelta(days=2)

        df_es = load_and_clean_data(sheet_url)
        sheet_targets, sheet_actuals, target_statuses = load_all_targets(
            TARGET_SALES_GEO_URL, TARGET_TRAFFIC_URL, TARGET_AI_TRAFFIC_URL, t_minus_2.year, today
        )

        try: df_gsc = load_gsc_data(GSC_CSV_URL)
        except: df_gsc = pd.DataFrame() 
        
        try: df_super = load_superset_data(SUPERSET_CSV_URL)
        except: df_super = pd.DataFrame()

        try: df_ai = load_ai_data(AI_CSV_URL)
        except: df_ai = pd.DataFrame()

        # ==========================================
        # 2. 界面绘制 & 数据同步按钮
        # ==========================================
        st.markdown(f"""
        <div class="welcome-banner">
            <h1>Hola, SEO Team!</h1>
            <p>Welcome back to Spain (ES) Global Dashboard • Syncing to real-time Date: {today.strftime('%Y-%m-%d')} (T-2 Anchor: {t_minus_2.strftime('%Y-%m-%d')})</p>
        </div>
        """, unsafe_allow_html=True)
        
        col_btn, _ = st.columns([1, 5])
        with col_btn:
            if st.button("🔄 Sync All Data"):
                load_and_clean_data.clear()
                load_all_targets.clear()
                load_gsc_data.clear()
                load_superset_data.clear()
                load_ai_data.clear()
                st.rerun()

        # ==========================================
        # 3. 口径 A：大盘日期映射与基础聚合函数
        # ==========================================
        date_mapping = {}
        for col in df_es.columns:
            if col not in ['Metric', 'Metric_Norm'] and '_重复_' not in str(col):
                col_s = str(col).strip()
                if re.match(r'^20\d{2}[-/.]\d{1,2}[-/.]\d{1,2}$', col_s):
                    try:
                        dt = pd.to_datetime(col_s).date()
                        date_mapping[col] = dt
                    except: pass

        def get_sum(metric_name, cols, is_currency=False):
            target = re.sub(r'\s+', '', metric_name).lower()
            data = df_es[df_es['Metric_Norm'] == target]
            if not data.empty and cols:
                vals = data[cols].iloc[0].astype(str).str.replace(',', '', regex=False)
                if is_currency: vals = vals.str.replace('$', '', regex=False)
                return pd.to_numeric(vals, errors='coerce').fillna(0).sum()
            return 0.0
            
        def get_latest(metric_name, cols):
            target = re.sub(r'\s+', '', metric_name).lower()
            data = df_es[df_es['Metric_Norm'] == target]
            if not data.empty and cols:
                vals = data[cols].iloc[0].replace(['None', 'nan', '', '#DIV/0!'], pd.NA).dropna()
                if not vals.empty:
                    val = str(vals.iloc[-1]).replace(',', '').replace('$', '')
                    return pd.to_numeric(val, errors='coerce')
            return 0

        def get_gsc_sum(df, cat_keyword, sub_keyword, start_d, end_d):
            if df.empty: return 0
            mask = (df['Date'] >= start_d) & (df['Date'] <= end_d)
            temp_df = df[mask]
            if temp_df.empty: return 0
            target_cat = norm_cat(cat_keyword)
            for col in temp_df.columns:
                if ' - ' in col:
                    c_cat, c_sub = col.split(' - ', 1)
                    if norm_cat(c_cat) == target_cat and c_sub.strip().lower() == sub_keyword.lower():
                        return temp_df[col].sum()
            return 0

        # ==========================================
        # 3.1 Target Achievement（自动读取目标 CSV + 月份切换 + GEO 11月前归零）
        # ==========================================
        default_target_month = f"{t_minus_2.year:04d}-{t_minus_2.month:02d}"

        month_set = {default_target_month}
        for dt in date_mapping.values():
            if dt <= today:
                month_set.add(f"{dt.year:04d}-{dt.month:02d}")
        for mk in sheet_targets.keys():
            if re.match(r'^\d{4}-\d{2}$', mk):
                month_set.add(mk)
        for mk in FALLBACK_MONTHLY_TARGETS.keys():
            if re.match(r'^\d{4}-\d{2}$', mk):
                month_set.add(mk)
        available_months = sorted(list(month_set), reverse=True)

        if "target_month_sel" not in st.session_state or st.session_state["target_month_sel"] not in available_months:
            st.session_state["target_month_sel"] = default_target_month

        def shift_target_month(delta_idx):
            curr_idx = available_months.index(st.session_state["target_month_sel"])
            new_idx = max(0, min(len(available_months) - 1, curr_idx + delta_idx))
            st.session_state["target_month_sel"] = available_months[new_idx]

        def reset_target_month():
            st.session_state["target_month_sel"] = default_target_month

        ta_head1, ta_head2 = st.columns([2, 3])
        with ta_head1:
            st.markdown('<div class="flex-center" style="margin:20px 0 8px 0;"><div class="icon-square bg-orange"><i class="fa-solid fa-bullseye"></i></div><h3 class="text-main" style="margin:0; font-size:22px;">Target Achievement</h3></div>', unsafe_allow_html=True)
        with ta_head2:
            st.markdown('<div style="height:18px;"></div>', unsafe_allow_html=True)
            m_c1, m_c2, m_c3, m_c4 = st.columns([1, 1.8, 1, 1.2])
            with m_c1:
                st.button("◀ 上个月", on_click=shift_target_month, args=(1,), use_container_width=True, key="btn_prev_month")
            with m_c2:
                selected_month = st.selectbox("选择目标月份", available_months, key="target_month_sel", label_visibility="collapsed")
            with m_c3:
                st.button("下个月 ▶", on_click=shift_target_month, args=(-1,), use_container_width=True, key="btn_next_month")
            with m_c4:
                st.button("默认 T-2 月", on_click=reset_target_month, use_container_width=True, key="btn_reset_month")

        sel_y, sel_m = map(int, selected_month.split("-"))
        sel_last_day = calendar.monthrange(sel_y, sel_m)[1]
        sel_month_start = date(sel_y, sel_m, 1)
        sel_month_end = min(date(sel_y, sel_m, sel_last_day), today) if (sel_y == current_year and sel_m == current_month) else date(sel_y, sel_m, sel_last_day)

        sel_month_cols = [col for col, dt in date_mapping.items() if sel_month_start <= dt <= sel_month_end]
        daily_sales = get_sum('Superset SEO销售额', sel_month_cols, True)
        daily_traffic = get_sum('SEO流量', sel_month_cols)
        daily_geo_sales = get_sum('Superset GEO销售额', sel_month_cols, True)
        daily_ai_traffic = get_sum('AI Assistant 流量', sel_month_cols)

        is_completed_month = selected_month < default_target_month
        def resolve_actual_value(field_key, daily_val, prefer_sheet_always=False):
            has_sheet_act = (selected_month in sheet_actuals) and (field_key in sheet_actuals[selected_month]) and (sheet_actuals[selected_month][field_key] > 0)
            if has_sheet_act and (prefer_sheet_always or is_completed_month):
                return float(sheet_actuals[selected_month][field_key])
            return float(daily_val)

        sel_sales      = resolve_actual_value("sales", daily_sales, prefer_sheet_always=False)
        sel_traffic    = resolve_actual_value("traffic", daily_traffic, prefer_sheet_always=True)
        sel_geo_sales  = resolve_actual_value("geo_sales", daily_geo_sales, prefer_sheet_always=False)
        sel_ai_traffic = resolve_actual_value("ai_traffic", daily_ai_traffic, prefer_sheet_always=True)

        def resolve_target_value(field_key):
            if field_key in ("geo_sales", "ai_traffic") and selected_month < GEO_START_MONTH:
                return 0.0, "11月起设立"
            if selected_month in sheet_targets and field_key in sheet_targets[selected_month]:
                return float(sheet_targets[selected_month][field_key]), "Google Sheets"
            if selected_month in FALLBACK_MONTHLY_TARGETS and field_key in FALLBACK_MONTHLY_TARGETS[selected_month]:
                return float(FALLBACK_MONTHLY_TARGETS[selected_month][field_key]), "本地兜底"
            return float(FALLBACK_MONTHLY_TARGETS["_default"][field_key]), "未设置"

        target_sales, src_sales = resolve_target_value("sales")
        target_traffic, src_traffic = resolve_target_value("traffic")
        target_geo_sales, src_geo_sales = resolve_target_value("geo_sales")
        target_ai_traffic, src_ai_traffic = resolve_target_value("ai_traffic")

        with st.expander(f"🔧 {selected_month} 目标数据源校验 / 临时预览覆写（只读同步，不写入链接）"):
            use_override = st.checkbox("启用临时手动覆写（仅当前页面预览）", value=False, key=f"override_chk_{selected_month}")
            if use_override:
                ov1, ov2, ov3, ov4 = st.columns(4)
                with ov1:
                    target_sales = st.number_input("🎯 Target Sales ($)", min_value=0.0, value=float(target_sales), step=100.0, key=f"ov_sales_{selected_month}")
                    src_sales = "临时覆写"
                with ov2:
                    target_traffic = st.number_input("⚡ Target Traffic", min_value=0, value=int(target_traffic), step=100, key=f"ov_traf_{selected_month}")
                    src_traffic = "临时覆写"
                with ov3:
                    target_geo_sales = st.number_input("✨ Target GEO Sales ($)", min_value=0.0, value=float(target_geo_sales), step=50.0, key=f"ov_geo_{selected_month}")
                    src_geo_sales = "临时覆写"
                with ov4:
                    target_ai_traffic = st.number_input("🤖 Target AI Traffic", min_value=0, value=int(target_ai_traffic), step=50, key=f"ov_ai_{selected_month}")
                    src_ai_traffic = "临时覆写"

            status_rows = []
            for label, key in [("SEO & GEO 销售额目标表 (D/P列)", "sales_geo"), ("月度流量目标表 (D列)", "traffic"), ("GEO 流量目标表 (D列)", "ai_traffic")]:
                st_i = target_statuses.get(key, {})
                status_rows.append({
                    "目标表": label,
                    "同步状态": "✅ 成功" if st_i.get("ok") else f"⚠️ 失败: {st_i.get('error')}",
                    "解析月份数": st_i.get("rows_matched", 0),
                    "表头预览": " // ".join(st_i.get("sample_headers", []))[:120]
                })
            st.dataframe(pd.DataFrame(status_rows), use_container_width=True, hide_index=True)

            if sheet_targets:
                parsed_preview = []
                for ym in sorted(sheet_targets.keys(), reverse=True):
                    t_m = sheet_targets.get(ym, {})
                    a_m = sheet_actuals.get(ym, {})
                    parsed_preview.append({
                        "月份": ym,
                        "SEO销售额目标(D)": t_m.get("sales", 0.0),
                        "SEO流量目标(D)": t_m.get("traffic", 0.0),
                        "GEO销售额目标(P)": t_m.get("geo_sales", 0.0) if ym >= GEO_START_MONTH else 0.0,
                        "GEO流量目标(D)": t_m.get("ai_traffic", 0.0) if ym >= GEO_START_MONTH else 0.0,
                        "表内实际销售额": a_m.get("sales", None),
                        "表内实际流量": a_m.get("traffic", None),
                    })
                st.caption("📋 已从三张 Google Sheets 实时解析的 ES 月度目标明细：")
                st.dataframe(pd.DataFrame(parsed_preview), use_container_width=True, hide_index=True)

        def source_badge(src_text):
            if src_text == "Google Sheets":
                return '<span class="source-tag source-sheet">Sheet 自动同步</span>'
            if src_text == "临时覆写":
                return '<span class="source-tag source-override">临时预览</span>'
            if src_text in ("11月起设立", "未设置"):
                return f'<span class="source-tag source-none">{src_text}</span>'
            return f'<span class="source-tag source-fallback">{src_text}</span>'

        st.markdown(f"""
        <div class="target-pill-bar">
            <div class="target-pill">📅 统计月份：<strong>{selected_month}</strong> ({sel_month_start.strftime('%Y-%m-%d')} ~ {sel_month_end.strftime('%Y-%m-%d')})</div>
            <div class="target-pill">🎯 Target Sales: <strong>$ {target_sales:,.2f}</strong> {source_badge(src_sales)}</div>
            <div class="target-pill">⚡ Target Traffic: <strong>{target_traffic:,.0f}</strong> {source_badge(src_traffic)}</div>
            <div class="target-pill">✨ Target GEO Sales: <strong>$ {target_geo_sales:,.2f}</strong> {source_badge(src_geo_sales)}</div>
            <div class="target-pill">🤖 Target AI Traffic: <strong>{target_ai_traffic:,.0f}</strong> {source_badge(src_ai_traffic)}</div>
        </div>
        """, unsafe_allow_html=True)

        def calc_progress(actual, target):
            if target <= 0:
                return 0.0, "—", 0.0
            pct = (actual / target) * 100
            return min(pct, 100.0), f"{pct:.1f}%", max(0.0, target - actual)

        bar_sales, lbl_sales, gap_sales = calc_progress(sel_sales, target_sales)
        bar_traffic, lbl_traffic, gap_traffic = calc_progress(sel_traffic, target_traffic)
        bar_geo_sales, lbl_geo_sales, gap_geo_sales = calc_progress(sel_geo_sales, target_geo_sales)
        bar_ai_traffic, lbl_ai_traffic, gap_ai_traffic = calc_progress(sel_ai_traffic, target_ai_traffic)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"""
            <div class="soft-card">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
                    <div class="flex-center text-muted" style="font-size: 15px; font-weight: 500;"><i class="fa-solid fa-sack-dollar" style="color:#FF6475; margin-right:8px;"></i> Sales Progress ({selected_month})</div>
                    <div style="color: #FF6475; font-size: 14px; font-weight: 700;">Gap: $ {gap_sales:,.2f}</div>
                </div>
                <div style="margin-bottom: 28px; display: flex; align-items: baseline;">
                    <span class="text-main" style="font-size: 38px; font-weight: 700;">$ {sel_sales:,.2f}</span>
                    <span class="text-muted" style="font-size: 16px; margin-left: 8px;">/ $ {target_sales:,.2f}</span>
                </div>
                <div class="progress-track">
                    <div class="progress-fill-red" style="width: {bar_sales:.1f}%;"></div>
                    <span class="rocket-icon">🎯</span>
                </div>
                <div style="text-align: right; margin-top: 16px;">
                    <span style="color: #FF6475; font-weight: 800; font-size: 18px;">{lbl_sales}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
        with col2:
            st.markdown(f"""
            <div class="soft-card">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
                    <div class="flex-center text-muted" style="font-size: 15px; font-weight: 500;"><i class="fa-solid fa-users" style="color:#42D2E6; margin-right:8px;"></i> Traffic Progress ({selected_month})</div>
                    <div style="color: #42D2E6; font-size: 14px; font-weight: 700;">Gap: {gap_traffic:,.0f}</div>
                </div>
                <div style="margin-bottom: 28px; display: flex; align-items: baseline;">
                    <span class="text-main" style="font-size: 38px; font-weight: 700;">{sel_traffic:,.0f}</span>
                    <span class="text-muted" style="font-size: 16px; margin-left: 8px;">/ {target_traffic:,.0f}</span>
                </div>
                <div class="progress-track">
                    <div class="progress-fill-blue" style="width: {bar_traffic:.1f}%;"></div>
                    <span class="rocket-icon">⚡</span>
                </div>
                <div style="text-align: right; margin-top: 16px;">
                    <span style="color: #42D2E6; font-weight: 800; font-size: 18px;">{lbl_traffic}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

        col3, col4 = st.columns(2)
        with col3:
            st.markdown(f"""
            <div class="soft-card">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
                    <div class="flex-center text-muted" style="font-size: 15px; font-weight: 500;"><i class="fa-solid fa-wand-magic-sparkles" style="color:#7C3AED; margin-right:8px;"></i> GEO Sales Progress (Superset · {selected_month})</div>
                    <div style="color: #7C3AED; font-size: 14px; font-weight: 700;">Gap: $ {gap_geo_sales:,.2f}</div>
                </div>
                <div style="margin-bottom: 28px; display: flex; align-items: baseline;">
                    <span class="text-main" style="font-size: 38px; font-weight: 700;">$ {sel_geo_sales:,.2f}</span>
                    <span class="text-muted" style="font-size: 16px; margin-left: 8px;">/ $ {target_geo_sales:,.2f}</span>
                </div>
                <div class="progress-track">
                    <div class="progress-fill-purple" style="width: {bar_geo_sales:.1f}%;"></div>
                    <span class="rocket-icon">✨</span>
                </div>
                <div style="text-align: right; margin-top: 16px;">
                    <span style="color: #7C3AED; font-weight: 800; font-size: 18px;">{lbl_geo_sales}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col4:
            st.markdown(f"""
            <div class="soft-card">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
                    <div class="flex-center text-muted" style="font-size: 15px; font-weight: 500;"><i class="fa-solid fa-robot" style="color:#FFB000; margin-right:8px;"></i> AI Assistant Traffic Progress ({selected_month})</div>
                    <div style="color: #FFB000; font-size: 14px; font-weight: 700;">Gap: {gap_ai_traffic:,.0f}</div>
                </div>
                <div style="margin-bottom: 28px; display: flex; align-items: baseline;">
                    <span class="text-main" style="font-size: 38px; font-weight: 700;">{sel_ai_traffic:,.0f}</span>
                    <span class="text-muted" style="font-size: 16px; margin-left: 8px;">/ {target_ai_traffic:,.0f}</span>
                </div>
                <div class="progress-track">
                    <div class="progress-fill-orange" style="width: {bar_ai_traffic:.1f}%;"></div>
                    <span class="rocket-icon">🤖</span>
                </div>
                <div style="text-align: right; margin-top: 16px;">
                    <span style="color: #FFB000; font-weight: 800; font-size: 18px;">{lbl_ai_traffic}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

        # ==========================================
        # 3.2 MTD Monitoring（默认 T-2 所在月 + 自定义日期自动联动 MoM / YoY）
        # ==========================================
        default_mtd_end = t_minus_2
        default_mtd_start = date(default_mtd_end.year, default_mtd_end.month, 1)

        if "mtd_start_input" not in st.session_state:
            st.session_state["mtd_start_input"] = default_mtd_start
        if "mtd_end_input" not in st.session_state:
            st.session_state["mtd_end_input"] = default_mtd_end

        def reset_mtd_dates():
            st.session_state["mtd_start_input"] = default_mtd_start
            st.session_state["mtd_end_input"] = default_mtd_end

        mtd_h1, mtd_h2 = st.columns([1.8, 3.2])
        with mtd_h1:
            st.markdown('<div class="flex-center" style="margin:30px 0 8px 0;"><div class="icon-square bg-purple"><i class="fa-solid fa-chart-simple"></i></div><h3 class="text-main" style="margin:0; font-size:22px;">MTD Monitoring</h3></div>', unsafe_allow_html=True)
            st.caption(f"✦ 默认观测窗口为 T-2 所在月（{default_mtd_start.strftime('%Y-%m-%d')} ~ {default_mtd_end.strftime('%Y-%m-%d')}），修改下方日期后 MoM / YoY 自动对齐重算。")
        with mtd_h2:
            st.markdown('<div style="height:24px;"></div>', unsafe_allow_html=True)
            d_c1, d_c2, d_c3 = st.columns([1.2, 1.2, 1.1])
            with d_c1:
                mtd_start = st.date_input("📅 起始日期", format="YYYY-MM-DD", key="mtd_start_input")
            with d_c2:
                mtd_end = st.date_input("📅 结束日期", format="YYYY-MM-DD", key="mtd_end_input")
            with d_c3:
                st.markdown('<div style="height:28px;"></div>', unsafe_allow_html=True)
                st.button("↩️ 默认 T-2 MTD", on_click=reset_mtd_dates, use_container_width=True, key="btn_reset_mtd")

        if mtd_start > mtd_end:
            st.warning("⚠️ 起始日期晚于结束日期，已自动为您互换区间计算。")
            mtd_start, mtd_end = mtd_end, mtd_start

        lm_start = shift_months(mtd_start, -1)
        lm_end = shift_months(mtd_end, -1)
        ly_start = shift_months(mtd_start, -12)
        ly_end = shift_months(mtd_end, -12)

        curr_str = f"({mtd_start.strftime('%Y-%m-%d')} ~ {mtd_end.strftime('%Y-%m-%d')})"
        lm_str   = f"({lm_start.strftime('%Y-%m-%d')} ~ {lm_end.strftime('%Y-%m-%d')})"
        ly_str   = f"({ly_start.strftime('%Y-%m-%d')} ~ {ly_end.strftime('%Y-%m-%d')})"

        mtd_cols = [col for col, dt in date_mapping.items() if mtd_start <= dt <= mtd_end]
        lm_cols  = [col for col, dt in date_mapping.items() if lm_start <= dt <= lm_end]
        ly_cols  = [col for col, dt in date_mapping.items() if ly_start <= dt <= ly_end]

        mtd_sales = get_sum('Superset SEO销售额', mtd_cols, True)
        real_lm_sales = get_sum('Superset SEO销售额', lm_cols, True)
        real_ly_sales = get_sum('Superset SEO销售额', ly_cols, True)

        mtd_traffic = get_sum('SEO流量', mtd_cols)
        real_lm_traffic = get_sum('SEO流量', lm_cols)
        real_ly_traffic = get_sum('SEO流量', ly_cols)

        target_gsc_cat = '点击(非品牌词非Blog非utm)'
        mtd_gsc_clicks = get_gsc_sum(df_gsc, target_gsc_cat, 'clicks', mtd_start, mtd_end)
        real_lm_gsc_clicks = get_gsc_sum(df_gsc, target_gsc_cat, 'clicks', lm_start, lm_end)
        real_ly_gsc_clicks = get_gsc_sum(df_gsc, target_gsc_cat, 'clicks', ly_start, ly_end)

        mtd_gsc_imp = get_gsc_sum(df_gsc, target_gsc_cat, 'impressions', mtd_start, mtd_end)
        real_lm_gsc_imp = get_gsc_sum(df_gsc, target_gsc_cat, 'impressions', lm_start, lm_end)
        real_ly_gsc_imp = get_gsc_sum(df_gsc, target_gsc_cat, 'impressions', ly_start, ly_end)

        mtd_geo_sales = get_sum('Superset GEO销售额', mtd_cols, True)
        real_lm_geo_sales = get_sum('Superset GEO销售额', lm_cols, True)
        real_ly_geo_sales = get_sum('Superset GEO销售额', ly_cols, True)

        mtd_ai_traffic = get_sum('AI Assistant 流量', mtd_cols)
        real_lm_ai_traffic = get_sum('AI Assistant 流量', lm_cols)
        real_ly_ai_traffic = get_sum('AI Assistant 流量', ly_cols)

        def render_mtd_badge(curr_val, prev_val, tag_label):
            if prev_val == 0:
                if curr_val == 0:
                    return f'<span style="color: #8E8CA7; font-weight: 600; background: #F6F8FA; padding: 4px 12px; border-radius: 8px; font-size: 13px;">- 0.0% {tag_label}</span>'
                return f'<span style="color: #8E8CA7; font-weight: 600; background: #F6F8FA; padding: 4px 12px; border-radius: 8px; font-size: 13px;">N/A {tag_label}</span>'
            pct = ((curr_val - prev_val) / prev_val) * 100
            color = "#FF6475" if pct < 0 else "#22C55E"
            bg = "#FFF0F2" if pct < 0 else "#F0FDF4"
            arrow = "↓" if pct < 0 else "↑"
            return f'<span style="color: {color}; font-weight: 600; background: {bg}; padding: 4px 12px; border-radius: 8px; font-size: 13px;">{arrow} {abs(pct):.1f}% {tag_label}</span>'

        def render_mtd_card(title, curr_val, lm_val, ly_val, is_currency=False):
            fmt_curr = f"$ {curr_val:,.2f}" if is_currency else f"{curr_val:,.0f}"
            fmt_lm   = f"$ {lm_val:,.2f}"   if is_currency else f"{lm_val:,.0f}"
            fmt_ly   = f"$ {ly_val:,.2f}"   if is_currency else f"{ly_val:,.0f}"
            mom_badge = render_mtd_badge(curr_val, lm_val, "MoM")
            yoy_badge = render_mtd_badge(curr_val, ly_val, "YoY")
            st.markdown(f"""
            <div class="soft-card" style="display: flex; justify-content: space-between; text-align: left; padding-bottom:30px;">
                <div style="flex: 1;">
                    <p class="text-muted" style="font-size: 14px; margin-bottom: 8px;">{title} <span class="compare-date-str">{curr_str}</span></p>
                    <h2 class="text-main" style="margin: 0; font-size: 32px;">{fmt_curr}</h2>
                </div>
                <div style="flex: 1; border-left: 2px solid #F0F1F6; padding-left: 30px;">
                    <p class="text-muted" style="font-size: 14px; margin-bottom: 8px;">Last Month <span class="compare-date-str">{lm_str}</span></p>
                    <h2 class="text-main" style="margin: 0; font-size: 26px; margin-bottom: 12px;">{fmt_lm}</h2>
                    {mom_badge}
                </div>
                <div style="flex: 1; border-left: 2px solid #F0F1F6; padding-left: 30px;">
                    <p class="text-muted" style="font-size: 14px; margin-bottom: 8px;">Last Year <span class="compare-date-str">{ly_str}</span></p>
                    <h2 class="text-main" style="margin: 0; font-size: 26px; margin-bottom: 12px;">{fmt_ly}</h2>
                    {yoy_badge}
                </div>
            </div>
            """, unsafe_allow_html=True)

        render_mtd_card("Sales MTD", mtd_sales, real_lm_sales, real_ly_sales, is_currency=True)
        render_mtd_card("Traffic MTD", mtd_traffic, real_lm_traffic, real_ly_traffic, is_currency=False)
        render_mtd_card("Clicks MTD (非品牌词非Blog非utm)", mtd_gsc_clicks, real_lm_gsc_clicks, real_ly_gsc_clicks, is_currency=False)
        render_mtd_card("Impressions MTD (非品牌词非Blog非utm)", mtd_gsc_imp, real_lm_gsc_imp, real_ly_gsc_imp, is_currency=False)
        render_mtd_card("Superset GEO Sales MTD", mtd_geo_sales, real_lm_geo_sales, real_ly_geo_sales, is_currency=True)
        render_mtd_card("AI Assistant Traffic MTD", mtd_ai_traffic, real_lm_ai_traffic, real_ly_ai_traffic, is_currency=False)

        st.markdown('<br><hr style="border:1px solid #E2E8F0; margin: 20px 0;"><br>', unsafe_allow_html=True)

        # ==========================================
        # 4. & 5. 区间维度与计算 (Interval Analysis)
        # ==========================================
        valid_dates = list(date_mapping.values())
        min_date = min(valid_dates) if valid_dates else date.today()
        max_date = max(valid_dates) if valid_dates else date.today()

        header_col1, header_col2, header_col3 = st.columns([1.5, 1, 1])
        with header_col1:
            st.markdown('<div class="flex-center" style="margin-bottom:6px;"><div class="icon-square bg-blue"><i class="fa-regular fa-calendar"></i></div><h3 class="text-main" style="margin:0; font-size:22px;">Interval Analysis</h3></div>', unsafe_allow_html=True)
            st.caption("Modules below are strictly bounded by your date selection.")
        
        mtd_default_start = date(current_year, current_month, 1)
        mtd_default_end = today

        with header_col2:
            primary_dates = st.date_input("🗓️ Primary Date Range", [mtd_default_start, mtd_default_end])
        with header_col3:
            enable_compare = st.checkbox("🔄 Enable Trend Comparison")
            if enable_compare: compare_dates = st.date_input("🗓️ Compare Date Range", [min_date, max_date])
            else: compare_dates = []

        if len(primary_dates) == 2: start_d1, end_d1 = primary_dates
        else: start_d1 = end_d1 = primary_dates[0]
        filtered_cols_1 = [col for col, dt in date_mapping.items() if start_d1 <= dt <= end_d1]

        if enable_compare and len(compare_dates) == 2:
            start_d2, end_d2 = compare_dates
            filtered_cols_2 = [col for col, dt in date_mapping.items() if start_d2 <= dt <= end_d2]
        else: filtered_cols_2 = []

        int_traffic = get_sum('SEO流量', filtered_cols_1)
        int_blog = get_sum('SEO Blog 流量', filtered_cols_1)
        int_insite = get_sum('SEO 站内流量', filtered_cols_1)
        int_site_total = get_sum('网站总流量', filtered_cols_1)
        
        def calc_bounce_rate(cols):
            bounce_data = df_es[df_es['Metric_Norm'] == '跳出率']
            if not bounce_data.empty and cols:
                br_vals = bounce_data[cols].iloc[0].astype(str).str.replace('%', '', regex=False)
                br_series = pd.to_numeric(br_vals, errors='coerce').dropna()
                if not br_series.empty: return br_series.mean()
            return 0.0
            
        int_bounce_rate = calc_bounce_rate(filtered_cols_1)
        int_super_sales = get_sum('Superset SEO销售额', filtered_cols_1, True)
        int_ga4_sales = get_sum('GA4 SEO销售额', filtered_cols_1, True)
        ai_sales = get_sum('AI Assistant 销售额', filtered_cols_1, True)
        ai_traffic = get_sum('AI Assistant 流量', filtered_cols_1)
        google_index = get_latest('收录', filtered_cols_1)
        google_backlinks = get_latest('外链', filtered_cols_1)
        google_domain = get_latest('外链域名广度', filtered_cols_1)

        cmp_traffic = get_sum('SEO流量', filtered_cols_2) if enable_compare else 0
        cmp_blog = get_sum('SEO Blog 流量', filtered_cols_2) if enable_compare else 0
        cmp_insite = get_sum('SEO 站内流量', filtered_cols_2) if enable_compare else 0
        cmp_site_total = get_sum('网站总流量', filtered_cols_2) if enable_compare else 0
        cmp_bounce_rate = calc_bounce_rate(filtered_cols_2) if enable_compare else 0
        cmp_super_sales = get_sum('Superset SEO销售额', filtered_cols_2, True) if enable_compare else 0
        cmp_ga4_sales = get_sum('GA4 SEO销售额', filtered_cols_2, True) if enable_compare else 0
        
        def render_delta(curr, prev, reverse_color=False, is_pct=False):
            if not enable_compare or len(filtered_cols_2) == 0: return ""
            if prev == 0: return '<span style="font-size:12px; color:#8E8CA7; margin-left:8px; font-weight: 500;">(vs. --)</span>'
            diff = curr - prev
            pct = diff if is_pct else (diff / prev) * 100
            if diff > 0: color, arrow = ("#FF6475" if reverse_color else "#22C55E", "↑")
            elif diff < 0: color, arrow = ("#22C55E" if reverse_color else "#FF6475", "↓")
            else: color, arrow = ("#8E8CA7", "-")
            val_str = f"{abs(pct):.1f}pp" if is_pct else f"{abs(pct):.1f}%"
            return f'<span style="color:{color}; font-size:13px; font-weight:700; margin-left:10px;">{arrow} {val_str}</span>'

        st.markdown(f"""
        <div class="soft-card">
            <h4 class="text-main" style="margin-top: 0; margin-bottom: 24px; display: flex; align-items: center; font-size:18px;">
                <div class="icon-small bg-blue flex-center" style="justify-content:center;"><i class="fa-solid fa-filter"></i></div> Traffic Funnel Health
            </h4>
            <div style="display: flex; justify-content: space-between; border-bottom: 2px dashed #F0F1F6; padding-bottom: 24px; margin-bottom: 18px;">
                <div class="funnel-item" style="padding-left: 0;"><p class="funnel-title"><i class="fa-solid fa-circle funnel-dot" style="color:#2D235C;"></i> SEO 流量</p><p class="funnel-value">{int_traffic:,.0f} {render_delta(int_traffic, cmp_traffic)}</p></div>
                <div class="funnel-item"><p class="funnel-title"><i class="fa-solid fa-circle funnel-dot" style="color:#42D2E6;"></i> SEO Blog 流量</p><p class="funnel-value">{int_blog:,.0f} {render_delta(int_blog, cmp_blog)}</p></div>
                <div class="funnel-item"><p class="funnel-title"><i class="fa-solid fa-circle funnel-dot" style="color:#FF6475;"></i> SEO 站内流量</p><p class="funnel-value">{int_insite:,.0f} {render_delta(int_insite, cmp_insite)}</p></div>
                <div class="funnel-item"><p class="funnel-title"><i class="fa-solid fa-circle funnel-dot" style="color:#FFB000;"></i> 网站总流量</p><p class="funnel-value">{int_site_total:,.0f} {render_delta(int_site_total, cmp_site_total)}</p></div>
                <div class="funnel-item"><p class="funnel-title"><i class="fa-solid fa-circle funnel-dot" style="color:#8E8CA7;"></i> 跳出率</p><p class="funnel-value">{int_bounce_rate:.2f}% {render_delta(int_bounce_rate, cmp_bounce_rate, reverse_color=True, is_pct=True)}</p></div>
            </div>
            <p class="text-muted" style="font-size: 12px; margin: 0;">✦ Traffic anomalies have been filtered. Cross-reference with bounce rate to assess channel quality.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div class="soft-card">
            <h4 class="text-main" style="margin-top: 0; margin-bottom: 24px; display: flex; align-items: center; font-size:18px;">
                <div class="icon-small bg-red flex-center" style="justify-content:center;"><i class="fa-solid fa-sack-dollar"></i></div> Sales Breakdown (Selected Interval)
            </h4>
            <div style="display: flex; gap: 20px;">
                <div class="inner-box box-light" style="flex: 1; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center;">
                    <p class="box-label text-muted" style="justify-content: center; margin-bottom: 8px;"><i class="fa-solid fa-circle" style="color:#FF6475; font-size:8px; margin-right:8px;"></i> Superset SEO Sales</p>
                    <div class="box-value-dark" style="font-size: 36px; justify-content: center;">$ {int_super_sales:,.2f} {render_delta(int_super_sales, cmp_super_sales)}</div>
                </div>
                <div class="inner-box box-light" style="flex: 1; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center;">
                    <p class="box-label text-muted" style="justify-content: center; margin-bottom: 8px;"><i class="fa-solid fa-circle" style="color:#FFB000; font-size:8px; margin-right:8px;"></i> GA4 SEO Sales</p>
                    <div class="box-value-dark" style="font-size: 36px; justify-content: center;">$ {int_ga4_sales:,.2f} {render_delta(int_ga4_sales, cmp_ga4_sales)}</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        col_ai, col_google = st.columns(2)
        with col_ai:
            st.markdown(f"""
            <div class="soft-card" style="height: 100%;">
                <p class="asset-card-title"><div class="icon-small bg-purple flex-center" style="display:inline-flex; justify-content:center; margin-bottom:-4px;"><i class="fa-solid fa-robot"></i></div> AI Assistant</p>
                <div style="display: flex; margin-top:24px;">
                    <div class="inner-box box-deep">
                        <p class="box-label" style="color:rgba(255,255,255,0.8);"><i class="fa-solid fa-circle" style="color:#FFB000; font-size:8px; margin-right:8px;"></i> AI Sales</p>
                        <p class="box-value-white">$ {ai_sales:,.2f}</p>
                    </div>
                    <div class="inner-box box-light">
                        <p class="box-label text-muted"><i class="fa-solid fa-circle" style="color:#2D235C; font-size:8px; margin-right:8px;"></i> AI Traffic</p>
                        <p class="box-value-dark">{ai_traffic:,.0f} {render_delta(ai_traffic, 0)}</p>
                    </div>
                </div>
                <p class="card-caption">Commercial value driven by AI Models.</p>
            </div>
            """, unsafe_allow_html=True)
            
        with col_google:
            st.markdown(f"""
            <div class="soft-card" style="height: 100%;">
                <p class="asset-card-title"><div class="icon-small bg-orange flex-center" style="display:inline-flex; justify-content:center; margin-bottom:-4px;"><i class="fa-brands fa-google"></i></div> Google Assets</p>
                <div style="display: flex; margin-top:24px;">
                    <div class="inner-box box-light" style="flex: 1.2;">
                        <p class="box-label text-muted"><i class="fa-solid fa-circle" style="color:#FFB000; font-size:8px; margin-right:8px;"></i> Indexing</p>
                        <p class="box-value-dark">{google_index:,.0f}</p>
                    </div>
                    <div class="inner-box box-light">
                        <p class="box-label text-muted"><i class="fa-solid fa-circle" style="color:#FF6475; font-size:8px; margin-right:8px;"></i> Backlinks</p>
                        <p class="box-value-dark">{google_backlinks:,.0f}</p>
                    </div>
                    <div class="inner-box box-light">
                        <p class="box-label text-muted"><i class="fa-solid fa-circle" style="color:#42D2E6; font-size:8px; margin-right:8px;"></i> Domains</p>
                        <p class="box-value-dark">{google_domain:,.0f}</p>
                    </div>
                </div>
                <p class="card-caption">Long-term domain authority and credibility accumulation.</p>
            </div>
            """, unsafe_allow_html=True)

        # ==========================================
        # 5.3 Interval 维度的专属趋势图 (流量 + 销售)
        # ==========================================
        def get_trend_series(metric, cols, is_curr=False):
            target = re.sub(r'\s+', '', metric).lower()
            data = df_es[df_es['Metric_Norm'] == target]
            if not data.empty and cols:
                vals = data[cols].iloc[0].astype(str).str.replace(',', '', regex=False)
                if is_curr: vals = vals.str.replace('$', '', regex=False)
                return pd.to_numeric(vals, errors='coerce').fillna(0).tolist()
            return []

        dates1 = [date_mapping[d].strftime('%Y-%m-%d') for d in filtered_cols_1]
        dates2 = [date_mapping[d].strftime('%Y-%m-%d') for d in filtered_cols_2] if filtered_cols_2 else []
        font_style = dict(family="Poppins, sans-serif", color="#8E8CA7")

        traffic_metrics_options = ['SEO流量', 'SEO Blog 流量', 'SEO 站内流量', '网站总流量']
        traffic_colors = {
            'SEO流量': '#2D235C', 'SEO Blog 流量': '#42D2E6', 
            'SEO 站内流量': '#FF6475', '网站总流量': '#FFB000'
        }

        st.markdown('<div class="soft-card" style="padding-bottom:10px; margin-top:24px;"><div class="flex-center" style="margin-bottom:20px; justify-content:space-between;"><div class="flex-center"><div class="icon-small bg-blue flex-center" style="justify-content:center;"><i class="fa-solid fa-chart-line"></i></div><span class="text-main" style="font-weight:700; font-size:16px;">Traffic Breakdown (Selected Interval)</span></div></div>', unsafe_allow_html=True)
        selected_traffic_metrics = st.multiselect("Select Traffic Metrics", traffic_metrics_options, default=['SEO流量', 'SEO Blog 流量', 'SEO 站内流量'], label_visibility="collapsed", key="interval_traffic_sel")

        fig_traffic = go.Figure()
        if not selected_traffic_metrics:
            fig_traffic.update_layout(annotations=[dict(text="Select at least one metric to display", xref="paper", yref="paper", showarrow=False, font=dict(size=14, color="#8E8CA7"))])
        else:
            for metric in selected_traffic_metrics:
                color = traffic_colors.get(metric, '#2D235C')
                t_trend1 = get_trend_series(metric, filtered_cols_1)
                t_trend2 = get_trend_series(metric, filtered_cols_2) if filtered_cols_2 else []

                if not t_trend2:
                    fig_traffic.add_trace(go.Scatter(x=dates1, y=t_trend1, mode='lines+markers', name=metric, line=dict(color=color, width=3, shape='spline'), marker=dict(size=6), fill='tozeroy', fillcolor=hex_to_rgba(color, 0.06), hovertemplate=f'{metric}<br>Date: %{{x}}<br>Traffic: %{{y:,}}<extra></extra>'))
                else:
                    max_len = max(len(t_trend1), len(t_trend2))
                    x_axis = [f"Day {i+1}" for i in range(max_len)]
                    fig_traffic.add_trace(go.Scatter(x=x_axis[:len(t_trend1)], y=t_trend1, mode='lines+markers', name=f'{metric} (Pri)', customdata=dates1, hovertemplate=f'{metric} - Pri (%{{customdata}})<br>Traffic: %{{y:,}}<extra></extra>', fill='tozeroy', fillcolor=hex_to_rgba(color, 0.06), line=dict(color=color, width=3, shape='spline'), marker=dict(size=6)))
                    fig_traffic.add_trace(go.Scatter(x=x_axis[:len(t_trend2)], y=t_trend2, mode='lines', name=f'{metric} (Cmp)', customdata=dates2, hovertemplate=f'{metric} - Cmp (%{{customdata}})<br>Traffic: %{{y:,}}<extra></extra>', line=dict(color=color, width=2.5, dash='dash', shape='spline')))

            fig_traffic.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=font_style))

        fig_traffic.update_layout(font=font_style, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(l=0, r=0, t=10, b=0), height=350, xaxis=dict(showgrid=True, gridcolor='#F0F1F6'), yaxis=dict(showgrid=True, gridcolor='#F0F1F6'))
        st.plotly_chart(fig_traffic, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

        sales_metrics_options = ['Superset SEO销售额', 'GA4 SEO销售额', 'Superset GEO销售额']
        sales_colors = {'Superset SEO销售额': '#FF6475', 'GA4 SEO销售额': '#FFB000', 'Superset GEO销售额': '#7C3AED'}

        st.markdown('<div class="soft-card" style="padding-bottom:10px;"><div class="flex-center" style="margin-bottom:20px; justify-content:space-between;"><div class="flex-center"><div class="icon-small bg-red flex-center" style="justify-content:center;"><i class="fa-solid fa-chart-area"></i></div><span class="text-main" style="font-weight:700; font-size:16px;">Sales Trend Breakdown (Selected Interval)</span></div></div>', unsafe_allow_html=True)
        selected_sales_metrics = st.multiselect("Select Sales Metrics", sales_metrics_options, default=['Superset SEO销售额', 'GA4 SEO销售额'], label_visibility="collapsed", key="interval_sales_sel")

        fig_sales = go.Figure()
        if not selected_sales_metrics:
            fig_sales.update_layout(annotations=[dict(text="Select at least one metric to display", xref="paper", yref="paper", showarrow=False, font=dict(size=14, color="#8E8CA7"))])
        else:
            for metric in selected_sales_metrics:
                color = sales_colors.get(metric, '#FF6475')
                s_trend1 = get_trend_series(metric, filtered_cols_1, True)
                s_trend2 = get_trend_series(metric, filtered_cols_2, True) if filtered_cols_2 else []

                if not s_trend2:
                    fig_sales.add_trace(go.Scatter(x=dates1, y=s_trend1, mode='lines+markers', name=metric, line=dict(color=color, width=3, shape='spline'), marker=dict(size=6), fill='tozeroy', fillcolor=hex_to_rgba(color, 0.08), hovertemplate=f'{metric}<br>Date: %{{x}}<br>Sales: $%{{y:,.2f}}<extra></extra>'))
                else:
                    max_len = max(len(s_trend1), len(s_trend2))
                    x_axis = [f"Day {i+1}" for i in range(max_len)]
                    fig_sales.add_trace(go.Scatter(x=x_axis[:len(s_trend1)], y=s_trend1, mode='lines+markers', name=f'{metric} (Pri)', customdata=dates1, hovertemplate=f'{metric} - Pri (%{{customdata}})<br>Sales: $%{{y:,.2f}}<extra></extra>', fill='tozeroy', fillcolor=hex_to_rgba(color, 0.08), line=dict(color=color, width=3, shape='spline'), marker=dict(size=6)))
                    fig_sales.add_trace(go.Scatter(x=x_axis[:len(s_trend2)], y=s_trend2, mode='lines', name=f'{metric} (Cmp)', customdata=dates2, hovertemplate=f'{metric} - Cmp (%{{customdata}})<br>Sales: $%{{y:,.2f}}<extra></extra>', line=dict(color=color, width=2.5, dash='dash', shape='spline')))

            fig_sales.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=font_style))

        fig_sales.update_layout(font=font_style, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(l=0, r=0, t=10, b=0), height=350, xaxis=dict(showgrid=True, gridcolor='#F0F1F6'), yaxis=dict(showgrid=True, gridcolor='#F0F1F6', tickprefix="$"))
        st.plotly_chart(fig_sales, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<br><hr style="border:1px solid #E2E8F0; margin: 20px 0;"><br>', unsafe_allow_html=True)

        # ==========================================
        # 6. Weekly Performance Comparison (AI Performance 3 行严格对应展示 Impressions)
        # ==========================================
        st.markdown('<div class="flex-center" style="margin-bottom:6px;"><div class="icon-square bg-green"><i class="fa-solid fa-table-columns"></i></div><h3 class="text-main" style="margin:0; font-size:22px;">Weekly Performance Comparison</h3></div>', unsafe_allow_html=True)
        st.caption("✦ Data dynamically aggregated from both Dashboards to mirror your manual report.")
        
        col_w1, col_w2, _ = st.columns([1, 1, 2])
        
        days_since_sunday = today.weekday() + 1 
        default_w2_end = today - timedelta(days=days_since_sunday)       # 上周日
        default_w2_start = default_w2_end - timedelta(days=6)            # 上周一
        default_w1_end = default_w2_start - timedelta(days=1)            # 上上周日
        default_w1_start = default_w1_end - timedelta(days=6)            # 上上周一
        
        with col_w1: wk_range1 = st.date_input("📅 Compare Date Range 1 (Previous)", [default_w1_start, default_w1_end])
        with col_w2: wk_range2 = st.date_input("📅 Compare Date Range 2 (Current)", [default_w2_start, default_w2_end])
            
        if len(wk_range1) == 2 and len(wk_range2) == 2:
            r1_start, r1_end = wk_range1
            r2_start, r2_end = wk_range2
            
            cols_r1 = [col for col, dt in date_mapping.items() if r1_start <= dt <= r1_end]
            cols_r2 = [col for col, dt in date_mapping.items() if r2_start <= dt <= r2_end]
            
            if not df_gsc.empty:
                df_gsc_r1 = df_gsc[(df_gsc['Date'] >= r1_start) & (df_gsc['Date'] <= r1_end)]
                df_gsc_r2 = df_gsc[(df_gsc['Date'] >= r2_start) & (df_gsc['Date'] <= r2_end)]
            else:
                df_gsc_r1 = pd.DataFrame()
                df_gsc_r2 = pd.DataFrame()

            if not df_ai.empty:
                df_ai_r1 = df_ai[(df_ai['Date'] >= r1_start) & (df_ai['Date'] <= r1_end)]
                df_ai_r2 = df_ai[(df_ai['Date'] >= r2_start) & (df_ai['Date'] <= r2_end)]
            else:
                df_ai_r1 = pd.DataFrame()
                df_ai_r2 = pd.DataFrame()
                
            def get_gsc_val(df, cat):
                if df.empty: return 0
                target_cat = norm_cat(cat)
                for col in df.columns:
                    if ' - ' in col:
                        c_cat, c_sub = col.split(' - ', 1)
                        if norm_cat(c_cat) == target_cat and c_sub.strip().lower() in ['clicks', '点击', '点击次数']:
                            return df[col].sum()
                    elif norm_cat(col) == target_cat:
                        return df[col].sum()
                return 0

            # 💡 核心修复：周对比表中的 AI Performance 三行严格对应 Impressions（展示），不抓 Clicks/CTR
            def get_ai_val(df, cat, metric='impressions'):
                if df.empty: return 0
                target_norm = norm_cat(cat)
                target_aliases = {target_norm}
                if target_norm == norm_cat("AI Performance（总）"):
                    target_aliases.add(norm_cat("AI Performance（GSC）"))
                    target_aliases.add(norm_cat("AI Performance"))

                for col in df.columns:
                    if ' - ' in col:
                        c_cat, c_sub = col.split(' - ', 1)
                        if norm_cat(c_cat) in target_aliases and c_sub.strip().lower() == metric.lower():
                            return df[col].sum()

                for col in df.columns:
                    low = col.lower()
                    if norm_cat(col) in target_aliases and not any(k in low for k in ['click', '点击', 'ctr']):
                        return df[col].sum()
                return 0
                
            metrics_list = [
                ("销售额 (Superset)", "currency", "es", "Superset SEO销售额"),
                ("销售额 (GA4)", "currency", "es", "GA4 SEO销售额"),
                ("流量 (GA4)", "number", "es", "SEO流量"),
                ("流量 (Blog)", "number", "es", "SEO Blog 流量"),
                ("流量 (站内)", "number", "es", "SEO 站内流量"),
                ("流量 (AI assistant)", "number", "es", "AI Assistant 流量"),
                ("销售额 (AI assistant)", "currency", "es", "AI Assistant 销售额"),
                ("Superset GEO销售额", "currency", "es", "Superset GEO销售额"),
                ("AI Performance（总）", "number", "ai", "AI Performance（总）"),
                ("AI Performance（非Blog）", "number", "ai", "AI Performance（非Blog）"),
                ("AI Performance（Blog）", "number", "ai", "AI Performance（Blog）"),
                ("点击 (GSC)", "number", "gsc", "点击(GSC)"),
                ("点击 (非品牌词点击)", "number", "gsc", "点击(非品牌词点击)"),
                ("点击 (Blog)", "number", "gsc", "点击(Blog)"),
                ("点击 (非Blog)", "number", "gsc", "点击(非Blog)"),
                ("点击 (非品牌词非Blog)", "number", "gsc", "点击(非品牌词非Blog)"),
                ("点击 (非品牌词非Blog非utm)", "number", "gsc", "点击(非品牌词非Blog非utm)")
            ]
            
            raw_table_data = []
            for m_name, m_type, src, m_key in metrics_list:
                is_curr = (m_type == "currency")
                if src == "es":
                    v1 = get_sum(m_key, cols_r1, is_curr)
                    v2 = get_sum(m_key, cols_r2, is_curr)
                elif src == "ai":
                    v1 = get_ai_val(df_ai_r1, m_key, metric='impressions')
                    v2 = get_ai_val(df_ai_r2, m_key, metric='impressions')
                else:
                    v1 = get_gsc_val(df_gsc_r1, m_key)
                    v2 = get_gsc_val(df_gsc_r2, m_key)
                raw_table_data.append({"日期": m_name, "W1": v1, "W2": v2, "_type": m_type})
            
            df_compare_base = pd.DataFrame(raw_table_data)
            table_container = st.empty()
            
            with st.expander("⚙️Edit Raw Values"):
                st.info("💡 在此处修改 W1 或 W2 的数值")
                edited_df = st.data_editor(
                    df_compare_base[["日期", "W1", "W2"]],
                    column_config={
                        "日期": st.column_config.TextColumn("指标名称", disabled=True),
                        "W1": st.column_config.NumberColumn(f"{r1_start.strftime('%-m/%-d')}-{r1_end.strftime('%-m/%-d')}", format="%.2f"),
                        "W2": st.column_config.NumberColumn(f"{r2_start.strftime('%-m/%-d')}-{r2_end.strftime('%-m/%-d')}", format="%.2f"),
                    },
                    hide_index=True,
                    use_container_width=True
                )
                
            table_html = f"""
            <table class="wk-table" style="margin-bottom: 24px;">
                <tr>
                    <th>日期</th>
                    <th>{r1_start.strftime('%-m/%-d')}-{r1_end.strftime('%-m/%-d')}</th>
                    <th>{r2_start.strftime('%-m/%-d')}-{r2_end.strftime('%-m/%-d')}</th>
                    <th>环比变化</th>
                </tr>
            """
            
            for i, row in edited_df.iterrows():
                m_name = row["日期"]
                v1 = row["W1"]
                v2 = row["W2"]
                m_type = df_compare_base.loc[i, "_type"]
                is_curr = (m_type == "currency")

                v1_str = f"${v1:,.2f}" if is_curr else f"{v1:,.0f}"
                v2_str = f"${v2:,.2f}" if is_curr else f"{v2:,.0f}"

                if v1 == 0 and v2 == 0:
                    pct_str, color_class = ("0.00%", "")
                elif v1 == 0:
                    pct_str, color_class = ("+100.00%", "text-green")
                else:
                    pct = ((v2 - v1) / v1) * 100
                    pct_str = f"{pct:+.2f}%"
                    color_class = "text-green" if pct > 0 else ("text-red" if pct < 0 else "")
                
                table_html += f"<tr><td>{m_name}</td><td>{v1_str}</td><td class='{color_class}'>{v2_str}</td><td class='{color_class}'>{pct_str}</td></tr>"

            table_html += "</table>"
            table_container.markdown(table_html, unsafe_allow_html=True)

        st.markdown('<br><hr style="border:1px solid #E2E8F0; margin: 20px 0;"><br>', unsafe_allow_html=True)

        # ==========================================
        # 🌐 统一全局时间筛选器 (控制下方所有板块)
        # ==========================================
        st.markdown('<div class="flex-center" style="margin-bottom:6px;"><div class="icon-square bg-blue"><i class="fa-regular fa-calendar-check"></i></div><h3 class="text-main" style="margin:0; font-size:22px;">Global Date Filter</h3></div>', unsafe_allow_html=True)
        st.caption("✦ The date range selected here applies globally to Superset, GSC, AI Performance, and Raw Data Matrix modules below.")
        
        global_default_start = date(current_year, current_month, 1)
        global_date_range = st.date_input("🗓️ Select Global Date Range", [global_default_start, today], key="global_date_picker")

        if len(global_date_range) == 2:
            g_start, g_end = global_date_range
            global_cols_es = [col for col, dt in date_mapping.items() if g_start <= dt <= g_end]
            global_dates_es = [date_mapping[d].strftime('%Y-%m-%d') for d in global_cols_es]
        else:
            global_cols_es = []
            global_dates_es = []
            
        st.markdown('<br><hr style="border:1px dashed #E2E8F0; margin: 20px 0;"><br>', unsafe_allow_html=True)

        # ==========================================
        # 6.5 Superset Performance Tracking
        # ==========================================
        if not df_super.empty:
            st.markdown('<div class="flex-center" style="margin-bottom:20px;"><div class="icon-square bg-red"><i class="fa-solid fa-cart-shopping"></i></div><h3 class="text-main" style="margin:0; font-size:22px;">Superset Funnel Tracking</h3></div>', unsafe_allow_html=True)
            st.caption("✦ Analyze E-commerce funnel absolute volumes vs conversion rates simultaneously.")

            all_super_metrics = [c for c in df_super.columns if c not in ['时间', '_Sort_Date']]
            super_rate_metrics = [c for c in all_super_metrics if '率' in c]
            super_vol_metrics = [c for c in all_super_metrics if '率' not in c]

            col_s1, col_s2 = st.columns(2)
            with col_s1:
                sel_super_vols = st.multiselect("📦 Select Volume Metrics (Bar / Line)", super_vol_metrics, default=["访问量", "订单数"])
            with col_s2:
                sel_super_rates = st.multiselect("📈 Select Rate Metrics (Area / Line)", super_rate_metrics, default=["转化率", "加购率"])

            plot_sup_df = df_super.copy()
            if len(global_date_range) == 2:
                plot_sup_df = plot_sup_df[(plot_sup_df['_Sort_Date'] >= global_date_range[0]) & (plot_sup_df['_Sort_Date'] <= global_date_range[1])]

            def get_hover_format(m_name):
                if '额' in m_name or '美元' in m_name: return '$%{y:,.2f}'
                if '率' in m_name: return '%{y:.2f}%'
                return '%{y:,}'

            st.markdown('<div class="soft-card" style="padding-bottom:10px;"><div class="flex-center" style="margin-bottom:20px;"><div class="icon-small bg-blue flex-center" style="justify-content:center;"><i class="fa-solid fa-layer-group"></i></div><span class="text-main" style="font-weight:700; font-size:16px;">Funnel Volume Breakdown</span></div>', unsafe_allow_html=True)
            fig_sup_vol = make_subplots(specs=[[{"secondary_y": True}]])
            
            if not sel_super_vols:
                fig_sup_vol.update_layout(annotations=[dict(text="Select metrics above", xref="paper", yref="paper", showarrow=False, font=dict(size=14, color="#8E8CA7"))])
            else:
                vol_colors = ["#42D2E6", "#2D235C", "#FF6475", "#FFB000"]
                for i, metric in enumerate(sel_super_vols):
                    color = vol_colors[i % len(vol_colors)]
                    fmt = get_hover_format(metric)
                    if i == 0:
                        fig_sup_vol.add_trace(go.Bar(x=plot_sup_df['时间'], y=plot_sup_df[metric], name=metric, marker_color=hex_to_rgba(color, 0.4), hovertemplate=f'Time: %{{x}}<br>{metric}: {fmt}<extra></extra>'), secondary_y=False)
                    else:
                        fig_sup_vol.add_trace(go.Scatter(x=plot_sup_df['时间'], y=plot_sup_df[metric], mode='lines+markers', name=metric, line=dict(color=color, width=3, shape='spline'), marker=dict(size=6), hovertemplate=f'Time: %{{x}}<br>{metric}: {fmt}<extra></extra>'), secondary_y=True)
            
            fig_sup_vol.update_layout(font=font_style, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(l=0, r=0, t=10, b=0), height=350, legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
            fig_sup_vol.update_xaxes(showgrid=True, gridcolor='#F0F1F6')
            fig_sup_vol.update_yaxes(showgrid=True, gridcolor='#F0F1F6', secondary_y=False)
            fig_sup_vol.update_yaxes(showgrid=False, secondary_y=True)
            st.plotly_chart(fig_sup_vol, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown('<div class="soft-card" style="padding-bottom:10px;"><div class="flex-center" style="margin-bottom:20px;"><div class="icon-small bg-green flex-center" style="justify-content:center;"><i class="fa-solid fa-bolt"></i></div><span class="text-main" style="font-weight:700; font-size:16px;">Conversion Rate Health</span></div>', unsafe_allow_html=True)
            fig_sup_rate = make_subplots(specs=[[{"secondary_y": True}]])
            
            if not sel_super_rates:
                fig_sup_rate.update_layout(annotations=[dict(text="Select metrics above", xref="paper", yref="paper", showarrow=False, font=dict(size=14, color="#8E8CA7"))])
            else:
                rate_colors = ["#22C55E", "#FFB000", "#FF6475", "#42D2E6"]
                for i, metric in enumerate(sel_super_rates):
                    color = rate_colors[i % len(rate_colors)]
                    fmt = get_hover_format(metric)
                    if i == 0:
                        fig_sup_rate.add_trace(go.Scatter(x=plot_sup_df['时间'], y=plot_sup_df[metric], mode='lines', name=metric, line=dict(color=color, width=3, shape='spline'), fill='tozeroy', fillcolor=hex_to_rgba(color, 0.1), hovertemplate=f'Time: %{{x}}<br>{metric}: {fmt}<extra></extra>'), secondary_y=False)
                    else:
                        fig_sup_rate.add_trace(go.Scatter(x=plot_sup_df['时间'], y=plot_sup_df[metric], mode='lines+markers', name=metric, line=dict(color=color, width=3, shape='spline'), marker=dict(size=6), hovertemplate=f'Time: %{{x}}<br>{metric}: {fmt}<extra></extra>'), secondary_y=True)
            
            fig_sup_rate.update_layout(font=font_style, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(l=0, r=0, t=10, b=0), height=350, legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
            fig_sup_rate.update_xaxes(showgrid=True, gridcolor='#F0F1F6')
            fig_sup_rate.update_yaxes(showgrid=True, gridcolor='#F0F1F6', secondary_y=False, ticksuffix="%")
            fig_sup_rate.update_yaxes(showgrid=False, secondary_y=True, ticksuffix="%")
            st.plotly_chart(fig_sup_rate, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown('<br><hr style="border:1px solid #E2E8F0; margin: 20px 0;"><br>', unsafe_allow_html=True)

        # ==========================================
        # 7. GSC Performance Tracking
        # ==========================================
        if not df_gsc.empty:
            st.markdown('<div class="flex-center" style="margin-bottom:20px;"><div class="icon-square bg-orange"><i class="fa-brands fa-google"></i></div><h3 class="text-main" style="margin:0; font-size:22px;">GSC Performance Tracking</h3></div>', unsafe_allow_html=True)
            
            raw_cats = list(set([c.split(' - ')[0] for c in df_gsc.columns if ' - ' in c]))
            custom_order = ["点击(gsc)", "点击(非品牌词点击)", "点击(blog)", "点击(非blog)", "点击(非品牌词非blog)", "点击(非品牌词非blog非utm)"]
            def cat_sort_key(x):
                nx = norm_cat(x)
                return custom_order.index(nx) if nx in custom_order else 999
            
            gsc_categories = sorted(raw_cats, key=cat_sort_key)
            
            ctrl_col1, _ = st.columns([1, 1])
            with ctrl_col1:
                selected_gsc_cat = st.selectbox("🎯 Select Tracking Category for Deep Dive", gsc_categories)
            
            plot_gsc_df = df_gsc.copy()
            if len(global_date_range) == 2:
                plot_gsc_df = plot_gsc_df[(plot_gsc_df['Date'] >= global_date_range[0]) & (plot_gsc_df['Date'] <= global_date_range[1])]
            
            st.markdown(f'<div class="soft-card" style="padding-bottom:10px;"><div class="flex-center" style="margin-bottom:20px;"><div class="icon-small bg-blue flex-center" style="justify-content:center;"><i class="fa-solid fa-eye"></i></div><span class="text-main" style="font-weight:700; font-size:16px;">Volume: Impressions vs Clicks ({selected_gsc_cat})</span></div>', unsafe_allow_html=True)
            
            fig_vol = make_subplots(specs=[[{"secondary_y": True}]])
            col_imp = f"{selected_gsc_cat} - Impressions"
            if col_imp in plot_gsc_df.columns:
                fig_vol.add_trace(go.Bar(x=plot_gsc_df['Date'], y=plot_gsc_df[col_imp], name="Impressions", marker_color=hex_to_rgba("#42D2E6", 0.4), hovertemplate='Date: %{x}<br>Impressions: %{y:,}<extra></extra>'), secondary_y=False)
            col_clk = f"{selected_gsc_cat} - Clicks"
            if col_clk in plot_gsc_df.columns:
                fig_vol.add_trace(go.Scatter(x=plot_gsc_df['Date'], y=plot_gsc_df[col_clk], mode='lines+markers', name="Clicks", line=dict(color="#2D235C", width=3, shape='spline'), marker=dict(size=6), hovertemplate='Date: %{x}<br>Clicks: %{y:,}<extra></extra>'), secondary_y=True)
            
            fig_vol.update_layout(font=font_style, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(l=0, r=0, t=10, b=0), height=350, legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
            fig_vol.update_xaxes(showgrid=True, gridcolor='#F0F1F6')
            fig_vol.update_yaxes(showgrid=True, gridcolor='#F0F1F6', secondary_y=False)
            fig_vol.update_yaxes(showgrid=False, secondary_y=True)
            st.plotly_chart(fig_vol, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown(f'<div class="soft-card" style="padding-bottom:10px;"><div class="flex-center" style="margin-bottom:20px;"><div class="icon-small bg-orange flex-center" style="justify-content:center;"><i class="fa-solid fa-trophy"></i></div><span class="text-main" style="font-weight:700; font-size:16px;">Quality: CTR vs Position ({selected_gsc_cat})</span></div>', unsafe_allow_html=True)
            
            fig_qual = make_subplots(specs=[[{"secondary_y": True}]])
            col_ctr = f"{selected_gsc_cat} - CTR"
            if col_ctr in plot_gsc_df.columns:
                fig_qual.add_trace(go.Scatter(x=plot_gsc_df['Date'], y=plot_gsc_df[col_ctr], mode='lines', name="CTR (%)", line=dict(color="#22C55E", width=3, shape='spline'), fill='tozeroy', fillcolor=hex_to_rgba("#22C55E", 0.1), hovertemplate='Date: %{x}<br>CTR: %{y:.2f}%<extra></extra>'), secondary_y=False)
            col_pos = f"{selected_gsc_cat} - Position"
            if col_pos in plot_gsc_df.columns:
                fig_qual.add_trace(go.Scatter(x=plot_gsc_df['Date'], y=plot_gsc_df[col_pos], mode='lines+markers', name="Position", line=dict(color="#FFB000", width=3, shape='spline'), marker=dict(size=6), hovertemplate='Date: %{x}<br>Position: %{y:.1f}<extra></extra>'), secondary_y=True)
            
            fig_qual.update_layout(font=font_style, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(l=0, r=0, t=10, b=0), height=350, legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
            fig_qual.update_xaxes(showgrid=True, gridcolor='#F0F1F6')
            fig_qual.update_yaxes(showgrid=True, gridcolor='#F0F1F6', secondary_y=False, ticks="outside")
            fig_qual.update_yaxes(showgrid=False, secondary_y=True, autorange="reversed", title_text="Rank Position (Lower is better)", title_font=dict(size=11, color="#8E8CA7"))
            st.plotly_chart(fig_qual, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown('<br><hr style="border:1px solid #E2E8F0; margin: 20px 0;"><br>', unsafe_allow_html=True)

        # ==========================================
        # 7.5 AI Performance Tracking
        # ==========================================
        st.markdown('<div class="flex-center" style="margin-bottom:20px;"><div class="icon-square bg-purple"><i class="fa-solid fa-robot"></i></div><h3 class="text-main" style="margin:0; font-size:22px;">AI Performance Tracking</h3></div>', unsafe_allow_html=True)
        
        # --- 图表 1：AI Assistant Trend (Daily) ---
        st.markdown('<div class="soft-card" style="padding-bottom:10px;"><div class="flex-center" style="margin-bottom:20px; justify-content:space-between;"><div class="flex-center"><div class="icon-small bg-purple flex-center" style="justify-content:center;"><i class="fa-solid fa-chart-line"></i></div><span class="text-main" style="font-weight:700; font-size:16px;">AI Assistant Trend (Daily)</span></div></div>', unsafe_allow_html=True)
        
        fig_ai_daily = make_subplots(specs=[[{"secondary_y": True}]])
        ai_daily_sales = get_trend_series('AI Assistant 销售额', global_cols_es, is_curr=True)
        ai_daily_geo_sales = get_trend_series('Superset GEO销售额', global_cols_es, is_curr=True)
        ai_daily_traffic = get_trend_series('AI Assistant 流量', global_cols_es)
        
        if global_dates_es:
            fig_ai_daily.add_trace(go.Bar(x=global_dates_es, y=ai_daily_traffic, name="AI Assistant 流量", marker_color=hex_to_rgba("#2D235C", 0.4), hovertemplate='Date: %{x}<br>Traffic: %{y:,}<extra></extra>'), secondary_y=False)
            fig_ai_daily.add_trace(go.Scatter(x=global_dates_es, y=ai_daily_sales, mode='lines+markers', name="AI Assistant 销售额 ($)", line=dict(color="#FFB000", width=3, shape='spline'), marker=dict(size=6), hovertemplate='Date: %{x}<br>AI Sales: $%{y:,.2f}<extra></extra>'), secondary_y=True)
            fig_ai_daily.add_trace(go.Scatter(x=global_dates_es, y=ai_daily_geo_sales, mode='lines+markers', name="Superset GEO销售额 ($)", line=dict(color="#FF6475", width=3, shape='spline'), marker=dict(size=6), hovertemplate='Date: %{x}<br>GEO Sales: $%{y:,.2f}<extra></extra>'), secondary_y=True)
            
        fig_ai_daily.update_layout(font=font_style, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(l=0, r=0, t=10, b=0), height=350, legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
        fig_ai_daily.update_xaxes(showgrid=True, gridcolor='#F0F1F6')
        fig_ai_daily.update_yaxes(showgrid=True, gridcolor='#F0F1F6', secondary_y=False)
        fig_ai_daily.update_yaxes(showgrid=False, secondary_y=True, tickprefix="$")
        st.plotly_chart(fig_ai_daily, use_container_width=True)
        st.caption("✦ 备注：不包括 AI Overview / AI Mode")
        st.markdown('</div>', unsafe_allow_html=True)

        # --- 图表 2 & 3：AI Overview / AI Mode Performance（仿照 GSC 点击量样式：展示 vs 点击 + CTR） ---
        if not df_ai.empty:
            st.markdown('<div class="flex-center" style="margin:24px 0 16px 0;"><div class="icon-square bg-green"><i class="fa-solid fa-microchip"></i></div><h3 class="text-main" style="margin:0; font-size:20px;">AI Overview / AI Mode Performance</h3></div>', unsafe_allow_html=True)

            # 按标准化维度去重合并（兼容全/半角括号），并按固定业务顺序排序
            ai_dim_map = {}
            for c in df_ai.columns:
                if ' - ' in c:
                    d_name = c.split(' - ', 1)[0]
                    d_key = norm_cat(d_name)
                    if d_key not in ai_dim_map:
                        ai_dim_map[d_key] = d_name

            ai_custom_order = [
                norm_cat("AI Performance（总）"),
                norm_cat("AI Performance（GSC）"),
                norm_cat("AI Performance（非Blog）"),
                norm_cat("AI Performance（Blog）"),
            ]
            def ai_cat_sort_key(d_name):
                nk = norm_cat(d_name)
                return ai_custom_order.index(nk) if nk in ai_custom_order else 999

            ai_categories = sorted(list(ai_dim_map.values()), key=ai_cat_sort_key)

            ai_ctrl_col1, _ = st.columns([1, 1])
            with ai_ctrl_col1:
                selected_ai_cat = st.selectbox("🎯 Select AI Dimension for Deep Dive", ai_categories, key="ai_cat_sel")

            plot_ai_df = df_ai.copy()
            if len(global_date_range) == 2:
                plot_ai_df = plot_ai_df[(plot_ai_df['Date'] >= global_date_range[0]) & (plot_ai_df['Date'] <= global_date_range[1])]

            def find_ai_col(df_target, dim_name, sub_metric):
                t_key = norm_cat(dim_name)
                for c in df_target.columns:
                    if ' - ' in c:
                        c_dim, c_sub = c.split(' - ', 1)
                        if norm_cat(c_dim) == t_key and c_sub.strip().lower() == sub_metric.lower():
                            return c
                return None

            col_ai_imp = find_ai_col(plot_ai_df, selected_ai_cat, "Impressions")
            col_ai_clk = find_ai_col(plot_ai_df, selected_ai_cat, "Clicks")
            col_ai_ctr = find_ai_col(plot_ai_df, selected_ai_cat, "CTR")

            # 卡片 A：Volume: Impressions vs Clicks（严格复刻 GSC 点击量柱状 + 折线双轴样式）
            st.markdown(f'<div class="soft-card" style="padding-bottom:10px;"><div class="flex-center" style="margin-bottom:20px;"><div class="icon-small bg-blue flex-center" style="justify-content:center;"><i class="fa-solid fa-eye"></i></div><span class="text-main" style="font-weight:700; font-size:16px;">Volume: Impressions vs Clicks ({selected_ai_cat})</span></div>', unsafe_allow_html=True)

            fig_ai_vol = make_subplots(specs=[[{"secondary_y": True}]])
            if col_ai_imp in plot_ai_df.columns:
                fig_ai_vol.add_trace(
                    go.Bar(
                        x=plot_ai_df['Date'], y=plot_ai_df[col_ai_imp], name="Impressions",
                        marker_color=hex_to_rgba("#42D2E6", 0.4),
                        hovertemplate='Date: %{x}<br>Impressions: %{y:,}<extra></extra>'
                    ),
                    secondary_y=False
                )
            if col_ai_clk in plot_ai_df.columns:
                fig_ai_vol.add_trace(
                    go.Scatter(
                        x=plot_ai_df['Date'], y=plot_ai_df[col_ai_clk], mode='lines+markers', name="Clicks",
                        line=dict(color="#2D235C", width=3, shape='spline'), marker=dict(size=6),
                        hovertemplate='Date: %{x}<br>Clicks: %{y:,}<extra></extra>'
                    ),
                    secondary_y=True
                )

            fig_ai_vol.update_layout(font=font_style, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(l=0, r=0, t=10, b=0), height=350, legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
            fig_ai_vol.update_xaxes(showgrid=True, gridcolor='#F0F1F6')
            fig_ai_vol.update_yaxes(showgrid=True, gridcolor='#F0F1F6', secondary_y=False)
            fig_ai_vol.update_yaxes(showgrid=False, secondary_y=True)
            st.plotly_chart(fig_ai_vol, use_container_width=True)
            st.caption("✦ 备注：只包括 AI Overview / AI Mode")
            st.markdown('</div>', unsafe_allow_html=True)

            # 卡片 B：Quality: CTR（仿照 GSC Quality 绿色面积折线样式）
            st.markdown(f'<div class="soft-card" style="padding-bottom:10px;"><div class="flex-center" style="margin-bottom:20px;"><div class="icon-small bg-orange flex-center" style="justify-content:center;"><i class="fa-solid fa-trophy"></i></div><span class="text-main" style="font-weight:700; font-size:16px;">Quality: CTR ({selected_ai_cat})</span></div>', unsafe_allow_html=True)

            fig_ai_ctr = go.Figure()
            if col_ai_ctr in plot_ai_df.columns:
                ctr_series = plot_ai_df[col_ai_ctr]
            elif (col_ai_clk in plot_ai_df.columns) and (col_ai_imp in plot_ai_df.columns):
                ctr_series = (plot_ai_df[col_ai_clk] / plot_ai_df[col_ai_imp].replace(0, pd.NA)).fillna(0) * 100
            else:
                ctr_series = None

            if ctr_series is not None:
                fig_ai_ctr.add_trace(
                    go.Scatter(
                        x=plot_ai_df['Date'], y=ctr_series, mode='lines+markers', name="CTR (%)",
                        line=dict(color="#22C55E", width=3, shape='spline'), marker=dict(size=5),
                        fill='tozeroy', fillcolor=hex_to_rgba("#22C55E", 0.1),
                        hovertemplate='Date: %{x}<br>CTR: %{y:.2f}%<extra></extra>'
                    )
                )

            fig_ai_ctr.update_layout(font=font_style, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(l=0, r=0, t=10, b=0), height=320, legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
            fig_ai_ctr.update_xaxes(showgrid=True, gridcolor='#F0F1F6')
            fig_ai_ctr.update_yaxes(showgrid=True, gridcolor='#F0F1F6', ticks="outside", ticksuffix="%")
            st.plotly_chart(fig_ai_ctr, use_container_width=True)
            st.caption("✦ 备注：只包括 AI Overview / AI Mode")
            st.markdown('</div>', unsafe_allow_html=True)

        # ==========================================
        # 8. 底层数据明细 (Raw Data Matrix)
        # ==========================================
        st.markdown('<div class="flex-center" style="margin:30px 0 20px 0;"><div class="icon-square bg-gray"><i class="fa-solid fa-table"></i></div><h3 class="text-main" style="margin:0; font-size:22px;">Raw Data Matrix</h3></div>', unsafe_allow_html=True)
        st.caption("✦ Table content dynamically updates based on the Global Date Filter above.")
        
        tab_raw1, tab_raw2, tab_raw3, tab_raw4 = st.tabs(["📊 Primary Dashboard Matrix", "📈 GSC Matrix", "🛒 Superset Matrix", "🤖 AI Matrix"])
        
        with tab_raw1:
            df_display = df_es[['Metric'] + global_cols_es].copy()
            df_display.columns = ['Metric'] + global_dates_es
            df_display = df_display.set_index('Metric')
            st.markdown('<div class="soft-card" style="padding: 16px;">', unsafe_allow_html=True)
            st.dataframe(df_display, use_container_width=True, height=450)
            st.markdown('</div>', unsafe_allow_html=True)
            
        with tab_raw2:
            if 'df_gsc' in locals() and not df_gsc.empty:
                display_gsc = df_gsc.copy()
                if len(global_date_range) == 2:
                    display_gsc = display_gsc[(display_gsc['Date'] >= global_date_range[0]) & (display_gsc['Date'] <= global_date_range[1])]
                st.markdown('<div class="soft-card" style="padding: 16px;">', unsafe_allow_html=True)
                st.dataframe(display_gsc.set_index("Date"), use_container_width=True, height=450)
                st.markdown('</div>', unsafe_allow_html=True)
                
        with tab_raw3:
            if 'df_super' in locals() and not df_super.empty:
                display_super = df_super.copy()
                if len(global_date_range) == 2:
                    display_super = display_super[(display_super['_Sort_Date'] >= global_date_range[0]) & (display_super['_Sort_Date'] <= global_date_range[1])]
                st.markdown('<div class="soft-card" style="padding: 16px;">', unsafe_allow_html=True)
                st.dataframe(display_super.set_index("时间").drop(columns=["_Sort_Date"], errors="ignore"), use_container_width=True, height=450)
                st.markdown('</div>', unsafe_allow_html=True)

        with tab_raw4:
            if 'df_ai' in locals() and not df_ai.empty:
                display_ai = df_ai.copy()
                if len(global_date_range) == 2:
                    display_ai = display_ai[(display_ai['Date'] >= global_date_range[0]) & (display_ai['Date'] <= global_date_range[1])]
                st.markdown('<div class="soft-card" style="padding: 16px;">', unsafe_allow_html=True)
                st.dataframe(display_ai.set_index("Date"), use_container_width=True, height=450)
                st.markdown('</div>', unsafe_allow_html=True)

except Exception as e:
    st.error("Error occurred during rendering:")
    st.write(e)
