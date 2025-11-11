import gspread
from google.oauth2.service_account import Credentials

def write_to_google_sheet(creds_file, sheet_url, rows):
    scopes = ["https://www.googleapis.com/auth/spreadsheets"]
    credentials = Credentials.from_service_account_file(creds_file, scopes=scopes)
    client = gspread.authorize(credentials)
    sheet = client.open_by_url(sheet_url)
    worksheet = sheet.worksheet("RPA 스토리크리에이터 검수")
    cleaned_rows = []
    for row in rows:
        new_row = list(row)
        if len(new_row) >= 3:
            new_row[2] = new_row[2].split('\n')[0]
        cleaned_rows.append(new_row)
    batch_size = 50
    for i in range(0, len(cleaned_rows), batch_size):
        batch = cleaned_rows[i:i+batch_size]
        worksheet.append_rows(batch, value_input_option='USER_ENTERED')
