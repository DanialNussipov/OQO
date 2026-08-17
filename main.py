import pandas as pd
import re
from fastapi import FastAPI, HTTPException
"""апишка принимает в себя номер группы и из этого выводит
среднюю цену, топ квартиру
"""
FILE_PATH = r'C:\\Users\\Danial\\Desktop\\Appartments\\Excel\\flats_dedup_almaty.xlsx'
df = pd.read_excel(FILE_PATH)

app = FastAPI(title="Flats Liquidity API")

DASH_RE = re.compile(r"[—–]")
EXCLAIM_RE = re.compile(r"[!‼]")
DIGIT_RE = re.compile(r"\d+\s*$")

def is_liquid(address: str) -> bool:
     if not isinstance(address, str) or not address.strip():
          return False
     if DASH_RE.search(address):
          return False
     if EXCLAIM_RE.search(address):
          return False
    
     last_segment = address.split(",")[-1].strip()
     if not DIGIT_RE.search(last_segment):
          return False
    
     return True

# df['fullAddress_clean'] = df['fullAddress'].fillna('').astype(str).str.strip()

# df['is_liquid'] = df['fullAddress_clean'].apply(is_liquid)
# liquid_df = df[df['is_liquid']].copy()


@app.get(
     '/group_info', 
     summary="Информация по группе"
)
def get_by_group(group_num: int):
     group_df = df[df['duplicateGroup'] == group_num]
     if group_df.empty:
          raise HTTPException(status_code=404, detail='Group is not found')
     
     counts = group_df['fullAddress'].value_counts()
     top_address = counts.index[0]
     top_address_count = int(counts.iloc[0])
     
     average_price = float(group_df['cost'].mean())
     is_liquid_address = is_liquid(top_address)
     
     return {
          "group_num": group_num,
          "top_address": top_address,
          "top_address_count": top_address_count,
          "average_price": average_price,
          "address_valid":is_liquid_address
    }