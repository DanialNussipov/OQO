import pandas as pd
import re
from fastapi import FastAPI, HTTPException

FILE_PATH = r'flats_dedup_almaty.xlsx'
df = pd.read_excel(FILE_PATH)

app = FastAPI(title="Flats Liquidity API")

DASH_RE = re.compile(r"[—–]")
EXCLAIM_RE = re.compile(r"[!‼]")
DIGIT_RE = re.compile(r"\d+([/a-zA-Zа-яА-Я0-9кК]*)\s*$")

def first_num_in_address(address: str) -> str: 
     parts = re.split(r',\s*|\s+[-—–]\s*', address)
     result = []
     for part in parts:
          item = part.strip()
          if not item:
              continue
            
          result.append(item)
          if re.match(r'^\d', item):
              break
     return ', '.join(result)     

def is_valid(address: str) -> bool:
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

@app.get(
     '/group_info', 
     tags=['Квартиры'],
     summary="Информация по группе"
)
def get_by_group(group_num: int) -> str:
     group_df = df[df['duplicateGroup'] == group_num]
     if group_df.empty:
          raise HTTPException(status_code=404, detail='Group is not found')
     #top address
     counts_address = group_df['fullAddress'].value_counts()
     zapas_address = first_num_in_address(str(counts_address.index[0]))
     top_address = None
     for address in counts_address.index:
          if is_valid(address):
               top_address = first_num_in_address(str(address))
               break
     if top_address == None:
          top_address = zapas_address
     # top_address_count = int(counts_address.iloc[0])
     #is liquid
     is_valid_address = bool(is_valid(top_address))
     #top_pubBY
     counts_pubBy = group_df['publishedBy'].value_counts()
     top_pubBy = str(counts_pubBy.index[0])
     #average price
     avg_cost = group_df['cost'].mean()
     average_price = int(avg_cost) if pd.notna(avg_cost) else None
     #top_area
     counts_area = group_df['area'].value_counts()
     top_area = int(counts_area.index[0])
     #room_count
     counts_room = group_df['roomCount'].value_counts()
     top_roomC = int(counts_room.index[0])
     #floor_count
     counts_floor = group_df['floor'].value_counts()
     top_floor = int(counts_floor.index[0])
     #total_floor
     counts_tot_floor = group_df['totalFloors'].value_counts()
     top_tot_floor = int(counts_tot_floor.index[0])
     #total_condition
     counts_condition = group_df['condition'].value_counts()
     top_condition = str(counts_condition.index[0])
     #top 'year'
     counts_year = group_df['constructionYear'].value_counts()
     top_year = int(counts_year.index[0])
     #top house type
     counts_Housetype = group_df['houseType'].value_counts()
     top_HouseType = str(counts_Housetype.index[0])
     
     record = f'address: {top_address}, valid: {bool(is_valid_address)}, publishedBy: {top_pubBy}, average cost: {average_price}, area: {top_area}, roomCount: {top_roomC}, floor: {top_floor}, totalFloors: {top_tot_floor}, houseType: {top_HouseType}, condition: {top_condition}, constructionYear: {top_year}'
     return record
#      return {
#           "group_num": group_num,
#           "top_address": top_address,
#           "address_valid":is_valid_address,
#           "top_published_by": top_pubBy,
#           "average_price": average_price,
#           "top_area":top_area,
#           "room_count": top_roomC,
#           "floor": top_floor,
#           "total_floor": top_tot_floor,
#           "top_house_type":top_HouseType,
#           "condition": top_condition,
#           "top_year":top_year
#     }