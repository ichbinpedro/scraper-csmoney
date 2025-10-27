import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import random
import pandas as pd
import os

driver = uc.Chrome()
url = "https://wiki.cs.money/"
driver.get(url)

if os.path.exists('skins.csv'):
    df = pd.read_csv('skins.csv')

skins_data = []
skin_dict = {}
def wait():
    tempo = random.randint(1, 3)
    for i in range(tempo):
        print(f'faltam {tempo - i} segundos')
        time.sleep(1)

def wait_smart(by, selector, timeout=10):
    return WebDriverWait(driver, timeout).until(EC.presence_of_element_located((by, selector)))


def save_to_csv(data):
    df = pd.DataFrame([data])
    file_exists = os.path.isfile('skins.csv')
    df.to_csv('skins.csv', mode='a', header=not file_exists, index=False)

def parse_price(prices, idx):
    try:
        if idx < len(prices):
            price_str = prices[idx].replace("$", "").replace("-", "").replace(" ","").strip()
            return float(price_str) if price_str else None
        else:
            return None
    except:
        return None

def skinprice(childurl, parenturl):
    driver.get(childurl)
    wait()
    try:
        row = wait_smart(By.CLASS_NAME, "yyofkzfzpvevfrzbkbcwiwleal")
        wait()
        cells = row.find_elements(By.CSS_SELECTOR, ".cbwkznqqznnkaacmmnkbomescp")

        name_parts = driver.find_elements(By.CSS_SELECTOR, ".rrbeermoxirewpzrlebllezmkl.oyiygzwotwbpleusjwtdjioqoi")
        name = (name_parts[0].text, name_parts[1].text) if len(name_parts) >= 2 else ("Desconhecido", "")

        prices = [cell.text for cell in cells[1:]]

        if (len(cells)>=8):
            skin_dict = {
                'names': f"{name[0]} | {name[1]}",
                'FNprices': parse_price(prices, 0),
                'MWprices': parse_price(prices, 1),
                'FTprices': parse_price(prices, 2),
                'WWPrices': parse_price(prices, 3),
                'BTPrices': parse_price(prices, 4)
            }
            print(len(cells))
        else:
            skin_dict = {
            'names': f"{name[0]} | {name[1]}",
            'FNprices': parse_price(prices, 0),
            'MWprices': parse_price(prices, 1)
            }
            print(cells)
            print(len(cells))
            
        
        save_to_csv(skin_dict)
        print(f'{name} coletado com sucesso: {skin_dict}')

    except Exception as e:
        print(f'errro ao extrair dados do child: {e}')
    finally:
        driver.get(parenturl)
        wait()



def pricefinder():
    newparenturls = []
    allknives = driver.find_elements(By.CSS_SELECTOR, ".lmsbqvpohrgkuqcjnazpsscown.undefined")

    for allknife in allknives[16:]:
        try:
            href = allknife.find_element(By.CLASS_NAME, "bhkmoirkzmffnkeqywoklmkndv").get_attribute("href")
            newparenturls.append(href)
            wait()
        except Exception as e:
            print(f"erro ao pegar link do item: {e}")

    for newparenturl in newparenturls:
        driver.get(newparenturl)
        wait()
        newchildurls = []

        try:
            wait_smart(By.CSS_SELECTOR, ".fqxjvqxelpfexncpsqobbsxfbw.mjgivxnuwlbjqjvoryunwckxee")
            wait()
            knives = driver.find_elements(By.CSS_SELECTOR, ".fqxjvqxelpfexncpsqobbsxfbw.mjgivxnuwlbjqjvoryunwckxee")
            wait()
        except:
            continue

        is_item_page = "case" not in newparenturl and "key" not in newparenturl and "agent" not in newparenturl
        
        if knives and is_item_page:
            for knife in knives:
                try:
                    
                    href = knife.find_element(By.CLASS_NAME, "blzuifkxmlnzwzwpwjzrrtwcse").get_attribute("href")
                    newchildurls.append(href)
                    print(f' {href} coletado com sucesso.')
                    wait()
                    
                except:
                    continue
        else:
            for knife in knives:
                try:
                    boxprices = knife.find_element(By.CLASS_NAME, "ribvzntfjepldppjrgkwabviqq").text
                    boxnames = knife.find_element(By.CLASS_NAME, "szvsuisjrrqalciyqqzoxoaubw").text
                    print(boxnames, boxprices)
                    
                    boxdict = {
                        'boxnames': boxnames,
                        'boxprices' : boxprices
                                }
                    save_to_csv(boxdict)
                except Exception as e:
                    print(f"erro ao salvar caixa: {e}")

        for newchildurl in newchildurls:
            try:
                skinprice(newchildurl, newparenturl)
            except Exception as e:
                print(f'erro ao conseguir os preços do item {e}')

try:
    pricefinder()
except Exception as e:
    print(f"Ocorreu um erro: {e}")
finally:
    print("Processo finalizado.")
    driver.quit()