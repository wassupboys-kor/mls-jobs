import json
import urllib.request
import urllib.parse
from datetime import datetime, timezone, timedelta
from bs4 import BeautifulSoup

KST = timezone(timedelta(hours=9))
now_str = datetime.now(KST).strftime("%Y-%m-%d %H:%M KST")

base_hospitals = [
    {"hospital": "서울대학교병원", "title": "공식 채용사이트 (신입·인턴 수시확인)", "part": "진단검사의학과·생리기능·핵의학과", "type": "신입·인턴", "region": "서울", "deadline": "상시확인", "url": "https://recruit.snuh.org/"},
    {"hospital": "분당서울대학교병원", "title": "특수검사부 등 보건직(임상병리사) 채용관", "part": "생리기능·진단검사의학과", "type": "인턴·신입", "region": "경기", "deadline": "공식채용관", "url": "https://snubh.recruiter.co.kr/"},
    {"hospital": "서울아산병원", "title": "인재채용 공식 사이트", "part": "진단검사의학과·생리기능·핵의학과", "type": "신입·인턴", "region": "서울", "deadline": "공식채용관", "url": "http://recruit.amc.seoul.kr/"},
    {"hospital": "삼성서울병원", "title": "인재채용 공식 사이트", "part": "진단검사의학과·생리기능·핵의학과", "type": "신입·인턴", "region": "서울", "deadline": "공식채용관", "url": "http://www.samsunghospital.com/home/recruit/main.do"},
    {"hospital": "연세의료원(세브란스)", "title": "신촌·강남·용인 통합 채용사이트", "part": "진단검사의학과·생리기능·핵의학과", "type": "신입·인턴", "region": "서울·경기", "deadline": "공식채용관", "url": "https://recruit.severance.healthcare/recruit/index.do"},
    {"hospital": "경북대학교병원", "title": "채용공고 공식 게시판", "part": "진단검사의학과·생리기능·핵의학과", "type": "신입·인턴", "region": "대구", "deadline": "공식채용관", "url": "https://knuh.kr/content/04information/02_01.asp"},
    {"hospital": "칠곡경북대학교병원", "title": "채용공고 공식 게시판", "part": "진단검사의학과·생리기능·핵의학과", "type": "신입·인턴", "region": "대구", "deadline": "공식채용관", "url": "https://www.knuch.kr/content/04info/11_01.asp"},
    {"hospital": "계명대학교 동산병원", "title": "채용공고 공식 게시판", "part": "진단검사의학과·생리기능·핵의학과", "type": "신입·인턴", "region": "대구", "deadline": "공식채용관", "url": "https://dongsan.dsmc.or.kr:49870/content/03intro/04_01.php"},
    {"hospital": "대구가톨릭대학교병원", "title": "채용사이트 공식 홈", "part": "진단검사의학과·생리기능·핵의학과", "type": "신입·인턴", "region": "대구", "deadline": "공식채용관", "url": "https://dcmc.recruiter.co.kr/career/home"},
    {"hospital": "양산부산대학교병원", "title": "채용사이트 공식 홈", "part": "진단검사의학과·생리기능·핵의학과", "type": "신입·인턴", "region": "경남", "deadline": "공식채용관", "url": "https://pnuyh.recruiter.co.kr/career/home"},
    {"hospital": "충남대학교병원", "title": "채용사이트 공식 홈", "part": "진단검사의학과·생리기능·핵의학과", "type": "신입·인턴", "region": "대전", "deadline": "공식채용관", "url": "https://cnuhinsa.recruiter.co.kr/career/home"},
    {"hospital": "전남대학교병원", "title": "채용공고 공식 게시판", "part": "진단검사의학과·생리기능·핵의학과", "type": "신입·인턴", "region": "광주", "deadline": "공식채용관", "url": "https://www.cnuh.com/cnuh/recruit/info.cs"}
]

crawled_jobs = []
try:
    query = urllib.parse.quote("임상병리사")
    url = f"https://www.saramin.co.kr/zf_user/search/recruit?searchType=search&searchword={query}&exp_cd=1"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=10).read().decode("utf-8", errors="ignore")
    soup = BeautifulSoup(html, "html.parser")

    for item in soup.select(".item_recruit")[:25]:
        title_el = item.select_one(".job_tit a")
        corp_el = item.select_one(".corp_name a")
        date_el = item.select_one(".job_date .date")
        cond_el = item.select_one(".job_condition")
        if not title_el or not corp_el:
            continue

        title = title_el.get_text(strip=True)
        hospital = corp_el.get_text(strip=True)
        deadline = date_el.get_text(strip=True) if date_el else "채용시마감"
        cond_text = cond_el.get_text(" ", strip=True) if cond_el else ""
        link = "https://www.saramin.co.kr" + title_el["href"]

        if any(bad in title for bad in ["조직병리", "해부병리", "세포병리", "병리과"]):
            continue

        part = "진단검사의학과"
        if any(k in title for k in ["생리", "기능", "심전도", "뇌파", "초음파", "폐기능"]):
            part = "생리기능"
        elif "핵의학" in title:
            part = "핵의학과"

        job_type = "인턴" if "인턴" in title else "신입·졸업예정"
        region = cond_text.split()[0] if cond_text else "전국"

        crawled_jobs.append({
            "hospital": hospital,
            "title": title,
            "part": part,
            "type": job_type,
            "region": region,
            "deadline": deadline,
            "url": link
        })
except Exception as e:
    print("Crawl warning:", e)

output = {
    "updated_at": now_str,
    "jobs": crawled_jobs + base_hospitals
}

with open("jobs.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)
