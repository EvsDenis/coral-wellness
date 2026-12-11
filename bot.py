import os, json, time, urllib.request, logging
from urllib.parse import urlencode

TOKEN = os.environ.get("BOT_TOKEN", "")
APP = "https://evsdenis.github.io/coral-wellness/"
CONTACT = "https://t.me/coralzhuk"
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
def api(method, payload):
    req = urllib.request.Request("https://api.telegram.org/bot"+TOKEN+"/"+method, json.dumps(payload).encode(), {"Content-Type":"application/json"})
    with urllib.request.urlopen(req, timeout=40) as response:
        result=json.load(response)
    if not result.get("ok"): raise RuntimeError("Telegram API rejected request")
    return result["result"]
def web(label, page="catalog"):
    return {"text":label,"web_app":{"url":APP+"?section="+page}}
def send(chat, text, keyboard=None):
    payload={"chat_id":chat,"text":text}
    if keyboard: payload["reply_markup"]={"inline_keyboard":keyboard}
    api("sendMessage",payload)
MENU=[[web("🛍 Открыть каталог")],[web("🛒 Корзина","cart"),web("📋 Подборки","collections")],[{"text":"💎 Преимущества клуба","callback_data":"club"},{"text":"🎁 Акции и новинки","callback_data":"offers"}],[{"text":"💬 Консультация с Дарьей","url":CONTACT}],[{"text":"📦 Мои заказы","callback_data":"orders"},{"text":"Помощь","callback_data":"help"}]]
WELCOME="🌿 Добро пожаловать в Coral Wellness!\n\nМеня зовут Дарья, я консультант Coral Club. Здесь вы можете изучить продукцию, сравнить клубные и розничные цены, собрать корзину и обратиться за консультацией.\n\nВыберите раздел ниже."
def handle(chat, command):
    if command in ("start","menu"): send(chat,WELCOME,MENU)
    elif command in ("catalog","cart","collections"): send(chat,"Откройте приложение:",[[web("Открыть",command)]])
    elif command=="club": send(chat,"В каталоге можно сравнить клубную и розничную цену. Регистрация доступна после оформления корзины.",[[web("Открыть каталог")]])
    elif command=="offers": send(chat,"Актуальные акции уточняйте у Дарьи. Автоматической синхронизации акций пока нет.",[[{"text":"Спросить Дарью","url":CONTACT}]])
    elif command in ("consult","orders"): send(chat,"Свяжитесь с Дарьей. Статусы заказов Coral Club пока не синхронизируются.",[[{"text":"Написать Дарье","url":CONTACT}]])
    else: send(chat,"Выберите раздел меню. Заказы оформляются через корзину Mini App.",MENU)
def main():
    if not TOKEN: raise SystemExit("Set BOT_TOKEN in environment")
    api("setMyCommands",{"commands":[{"command":k,"description":v} for k,v in [("start","Главное меню"),("catalog","Каталог"),("cart","Корзина"),("collections","Подборки"),("offers","Акции"),("club","Преимущества клуба"),("consult","Консультация"),("orders","Мои заказы"),("help","Помощь")]]})
    api("setMyDescription",{"description":"Coral Wellness — каталог продукции, клубные цены, корзина и консультации Дарьи."})
    api("setMyShortDescription",{"short_description":"Coral Wellness | Каталог Coral Club и консультации Дарьи."})
    api("setChatMenuButton",{"menu_button":{"type":"web_app","text":"Каталог","web_app":{"url":APP}}})
    offset=0
    while True:
        try:
            for u in api("getUpdates",{"offset":offset,"timeout":25,"allowed_updates":["message","callback_query"]}):
                offset=u["update_id"]+1
                try:
                    if "callback_query" in u:
                        q=u["callback_query"]; api("answerCallbackQuery",{"callback_query_id":q["id"]})
                        if q.get("message",{}).get("chat",{}).get("type")=="private": handle(q["message"]["chat"]["id"],q.get("data","help"))
                    else:
                        m=u.get("message",{})
                        if m.get("chat",{}).get("type")=="private":
                            handle(m["chat"]["id"],m.get("text","").split(" ")[0].split("@")[0].lstrip("/"))
                except Exception: logging.warning("Could not process update")
        except Exception: logging.warning("Polling unavailable; retrying");time.sleep(5)
if __name__=="__main__": main()
