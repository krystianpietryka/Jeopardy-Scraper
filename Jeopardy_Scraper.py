import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, parse_qs
import json
import time
import traceback
import os
from urllib.parse import urlparse, parse_qs

def get_game_id(game_link):
    return parse_qs(urlparse(game_link).query).get("game_id", [None])[0]

def get_season_number(season_link):
    return parse_qs(urlparse(season_link).query).get("season", [None])[0]

main_url = "https://j-archive.com/listseasons.php"

season_link_list = [
     "https://j-archive.com/showseason.php?season=42"
    ,"https://j-archive.com/showseason.php?season=41"
    ,"https://j-archive.com/showseason.php?season=40"
    ,"https://j-archive.com/showseason.php?season=39"
    ,"https://j-archive.com/showseason.php?season=38"
    ,"https://j-archive.com/showseason.php?season=37"
    ,"https://j-archive.com/showseason.php?season=36"
    ,"https://j-archive.com/showseason.php?season=35"
    ,"https://j-archive.com/showseason.php?season=34"
    ,"https://j-archive.com/showseason.php?season=33"
    ,"https://j-archive.com/showseason.php?season=32"
    ,"https://j-archive.com/showseason.php?season=31"
    ,"https://j-archive.com/showseason.php?season=30"
    ,"https://j-archive.com/showseason.php?season=29"
    ,"https://j-archive.com/showseason.php?season=28"
    ,"https://j-archive.com/showseason.php?season=27"
    ,"https://j-archive.com/showseason.php?season=26"
    ,"https://j-archive.com/showseason.php?season=25"
    ,"https://j-archive.com/showseason.php?season=24"
    ,"https://j-archive.com/showseason.php?season=23"
    ,"https://j-archive.com/showseason.php?season=22"
    ,"https://j-archive.com/showseason.php?season=21"
    ,"https://j-archive.com/showseason.php?season=20"
    ,"https://j-archive.com/showseason.php?season=19"
    ,"https://j-archive.com/showseason.php?season=18"
    ,"https://j-archive.com/showseason.php?season=17"
    ,"https://j-archive.com/showseason.php?season=16"
    ,"https://j-archive.com/showseason.php?season=15"
    ,"https://j-archive.com/showseason.php?season=14"
    ,"https://j-archive.com/showseason.php?season=13"
    ,"https://j-archive.com/showseason.php?season=12"
    ,"https://j-archive.com/showseason.php?season=11"
    ,"https://j-archive.com/showseason.php?season=10"
    ,"https://j-archive.com/showseason.php?season=9"
    ,"https://j-archive.com/showseason.php?season=8"
    ,"https://j-archive.com/showseason.php?season=7"
    ,"https://j-archive.com/showseason.php?season=6"
    ,"https://j-archive.com/showseason.php?season=5"
    ,"https://j-archive.com/showseason.php?season=4"
    ,"https://j-archive.com/showseason.php?season=3"
    ,"https://j-archive.com/showseason.php?season=2"
    ,"https://j-archive.com/showseason.php?season=1"
]


def fetch_soup(url, retries=3, delay=2):
    for attempt in range(retries):
        try:
            response = requests.get(url, timeout=10)

            if response.status_code == 200:
                return BeautifulSoup(response.content, "html.parser")

            print(f"[WARN] Status {response.status_code} for {url}")

        except requests.exceptions.RequestException as e:
            print(f"[ERROR] {e} on {url}")

        time.sleep(delay)

    print(f"[FAILED] Skipping {url}")
    return None


def create_season_game_link_json(season_link_list):
    # Return Dict of Season_Link:[Game_List_Links]
    def get_season_game_id_list (season_link):
        game_list_page = requests.get(season_link)
        game_list_soup = BeautifulSoup(game_list_page.content, "html.parser")
        game_ids = []

        for a in game_list_soup.find_all("a", title=True):
            href = a.get("href")
            if href:
                parsed = urlparse(href)
                query = parse_qs(parsed.query)
                game_id = query.get("game_id", [None])[0]
                if game_id:
                    game_ids.append("https://j-archive.com/showgame.php?game_id=" + game_id)
        return season_link, game_ids


    # Loop over Season links, call get_season_game_id_list
    season_game_id_dict = {}
    for season in range(len(season_link_list)): 
        season_link, game_ids = get_season_game_id_list(season_link_list[season])
        season_game_id_dict[season_link] = game_ids

    # Save to JSON
    with open("season_game_link_list.json", "w", encoding="utf-8") as f:
        json.dump(season_game_id_dict, f, indent=4)

#create_season_game_link_json(season_link_list)


def create_questions_collection(board_link):
    game_data_page = requests.get(board_link)
    game_data_soup = BeautifulSoup(game_data_page.content, "html.parser")
    first_round_clues = []
    second_round_clues=[]
    final_jeopardy_clue = []
    #extract first round category names in order
    first_round_categories = [
    cat.get_text(strip=True)
    for cat in game_data_soup.select("#jeopardy_round td.category_name")
    ]
    #extract second round category names in order
    second_round_categories = [
    cat.get_text(strip=True)
    for cat in game_data_soup.select("#double_jeopardy_round td.category_name")
    ]
    # print(first_round_categories)
    # print(second_round_categories)

    # Extract first round question data row by row
    rows = game_data_soup.select("#jeopardy_round table.round > tr")[1:]

    for row in rows:
        clue_cells = row.select("td.clue")

        for i, cell in enumerate(clue_cells):
            value_tag = cell.select_one(".clue_value")
            question_tags = cell.select("td.clue_text")
            answer_tag = cell.select_one(".correct_response")

            if not value_tag or not answer_tag or len(question_tags) < 1:
                continue

            value = value_tag.get_text(strip=True)
            question = question_tags[0].get_text(" ", strip=True)
            answer = answer_tag.get_text(" ", strip=True)

            first_round_clues.append({
                "category": first_round_categories[i],
                "value": value,
                "question": question,
                "answer": answer
            })
    #print(first_round_clues)

    # Extract second round question data row by row
    rows = game_data_soup.select("#double_jeopardy_round table.round > tr")[1:]

    for row in rows:
        clue_cells = row.select("td.clue")

        for i, cell in enumerate(clue_cells):
            value_tag = cell.select_one(".clue_value")
            question_tags = cell.select("td.clue_text")
            answer_tag = cell.select_one(".correct_response")

            if not value_tag or not answer_tag or len(question_tags) < 1:
                continue

            value = value_tag.get_text(strip=True)
            question = question_tags[0].get_text(" ", strip=True)
            answer = answer_tag.get_text(" ", strip=True)

            second_round_clues.append({
                "category": second_round_categories[i],
                "value": value,
                "question": question,
                "answer": answer
            })
    #print(second_round_clues)

    # Handle Final Jeopardy
    container = game_data_soup.select_one("#final_jeopardy_round")

    if not container:
        return None

    category = container.select_one(".category_name")
    question = container.select_one("#clue_FJ")
    answer = container.select_one(".correct_response")

    final_jeopardy_clue.append({
        "category": category.get_text(strip=True) if category else None,
        "value": "Final Jeopardy",
        "question": question.get_text(" ", strip=True) if question else None,
        "answer": answer.get_text(" ", strip=True) if answer else None
    })
    #print(final_jeopardy_clue)
    game_data = {
        "jeopardy": first_round_clues,
        "double_jeopardy": second_round_clues,
        "final_jeopardy": final_jeopardy_clue
    }
    #print(game_data)
    return game_data


def scrape_season(season_input):
    with open("season_game_link_list.json", "r", encoding="utf-8") as game_list_file:
        game_list_data = json.load(game_list_file)

    all_games = []
    skipped_games = []

    # Determine target season link
    target_season_link = None
    if "http" in str(season_input):
        target_season_link = season_input
    else:
        target_season_link = next(
            (link for link in game_list_data if f"season={season_input}" in link),
            None
        )

    if not target_season_link:
        print(f"[ERROR] Season not found: {season_input}")
        return

    game_links = game_list_data[target_season_link]
    season_number = get_season_number(target_season_link)

    for game_link in game_links:
        print(f"Processing {game_link}...")
        try:
            # Wrap the per-game code in try/except
            
            game_data = create_questions_collection(game_link)
            game_data["season_number"] = season_number
            game_data["game_id"] = get_game_id(game_link)
            game_data["game_url"] = game_link

            all_games.append(game_data)

            # rate limiting (be nice to server)
            time.sleep(1)

        except Exception as e:
            print(f"[SKIP] Failed to process {game_link} due to error: {e}")
            traceback.print_exc()
            skipped_games.append(game_link)
            continue  # continue to next game

    # Save successful games
    filename = f"season_{season_number}.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(all_games, f, indent=2)

    # Save skipped games for reference
    if skipped_games:
        skipped_filename = f"season_{season_number}_skipped.json"
        with open(skipped_filename, "w", encoding="utf-8") as f:
            json.dump(skipped_games, f, indent=2)
        print(f"[INFO] Skipped {len(skipped_games)} games, see {skipped_filename}")

    print(f"[INFO] Saved {len(all_games)} games to {filename}")


def extract_air_date(soup):
    import re
    title = soup.select_one("title")
    if not title:
        return None
    match = re.search(r"aired (\d{4}-\d{2}-\d{2})", title.get_text())
    return match.group(1) if match else None



def add_comments_and_dates_to_existing_json_files(folder_path="Season_Jsons"):
    json_files = [
        f for f in os.listdir(folder_path)
        if f.endswith(".json")
    ]

    for filename in json_files:
        full_path = os.path.join(folder_path, filename)
        print(f"\nProcessing file: {filename}")

        with open(full_path, "r", encoding="utf-8") as f:
            games = json.load(f)

        for i, game in enumerate(games):
            try:
                # skip  if already added
                if "game_comment" in game and "air_date" in game:
                    print(f"  Game {i+1}/{len(games)}: already updated")
                    continue

                print(f"  Game {i+1}/{len(games)}: {game['game_url']}")

                soup = fetch_soup(game["game_url"])

                if soup is None:
                    continue

                comment_tag = soup.select_one("#game_comments")
                game["game_comment"] = (comment_tag.get_text(strip=True) if comment_tag else None)
                game["air_date"] = extract_air_date(soup)

                # rate limiting (be nice to server)
                time.sleep(1)

            except Exception as e:
                print(f"[ERROR] Failed for {game['game_url']}: {e}")
                continue

        # overwrite file with updated data
        with open(full_path, "w", encoding="utf-8") as f:
            json.dump(games, f, indent=2)

        print(f"[DONE] Updated {filename}")

add_comments_and_dates_to_existing_json_files()


#scrape_season("https://j-archive.com/showseason.php?season=1")

#create_season_game_link_json(season_link_list)
