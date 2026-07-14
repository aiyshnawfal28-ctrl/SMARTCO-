def on_button_pressed_a():
    global jum1, jum2, jum3, jum4, bayaran
    huskylens.request()
    if huskylens.is_appear(1, HUSKYLENSResultType_t.HUSKYLENS_RESULT_BLOCK):
        jum1 += 1
    elif huskylens.is_appear(2, HUSKYLENSResultType_t.HUSKYLENS_RESULT_BLOCK):
        jum2 += 1
    elif huskylens.is_appear(3, HUSKYLENSResultType_t.HUSKYLENS_RESULT_BLOCK):
        jum3 += 1
    elif huskylens.is_appear(4, HUSKYLENSResultType_t.HUSKYLENS_RESULT_BLOCK):
        jum4 += 1
    else:
        basic.show_icon(IconNames.HEART)
    bayaran = jum1 * milo + (jum2 * roti + (jum3 * aiskrim + jum4 * Macaroni))
    basic.show_number(bayaran)
input.on_button_pressed(Button.A, on_button_pressed_a)

def restock():
    global stokroti, stokmilo, stokaiskrim, stock_mac
    stokroti += 20
    stokmilo += 30
    stokaiskrim += 20
    stock_mac += 30
def emptydailysales():
    global dailyjum1, dailyjum2, dailyjum3, dailyjum4
    dailyjum1 = 0
    dailyjum2 = 0
    dailyjum3 = 0
    dailyjum4 = 0

def on_button_pressed_ab():
    esp8266.send_telegram_message("8832249744:AAFEmgsvYo11NK_DT1DzxvY5muz69Ut2o64",
        "-1004415034840",
        "pendapatan pada hari ini ialah RM" + ("" + str(pendapatan)) + "milo telah di restok sebanyak" + ("" + str(rstokmilo)) + "kali. roti pula telah di restok sebanyak" + ("" + str(restokroti)) + "kali. aiskrim pula telah direstok" + ("" + str(restokaiskrim)) + "Bagi Macaroni pula" + ("" + str(rstok_mac)))
    if esp8266.is_telegram_message_sent():
        basic.show_icon(IconNames.MEH)
    else:
        basic.show_icon(IconNames.NO)
    emptytempvals()
    restock()
    esp8266.upload_thingspeak("GWUEQXK8LL4US6XF",
        dailyjum1,
        dailyjum2,
        dailyjum3,
        dailyjum4)
    emptydailysales()
input.on_button_pressed(Button.AB, on_button_pressed_ab)

def on_button_pressed_b():
    global pendapatan, bayaran, stokmilo, stokroti, stokaiskrim, stock_mac, noresit
    pendapatan += bayaran
    bayaran = 0
    stokmilo += 0 - jum1
    stokroti += 0 - jum2
    stokaiskrim += 0 - jum3
    stock_mac += 0 - jum4
    addtototalsales()
    emptytempvals()
    noresit += 1
input.on_button_pressed(Button.B, on_button_pressed_b)

def emptytempvals():
    pass

def on_gesture_shake():
    global bayaran
    emptytempvals()
    bayaran = 0
input.on_gesture(Gesture.SHAKE, on_gesture_shake)

def addtototalsales():
    global dailyjum1, dailyjum2, dailyjum3, dailyjum4
    dailyjum1 += jum1
    dailyjum2 += jum2
    dailyjum3 += jum3
    dailyjum4 += jum4
noresit = 0
dailyjum4 = 0
dailyjum3 = 0
dailyjum2 = 0
dailyjum1 = 0
bayaran = 0
Macaroni = 0
roti = 0
aiskrim = 0
milo = 0
pendapatan = 0
jum4 = 0
jum1 = 0
jum2 = 0
jum3 = 0
rstok_mac = 0
restokaiskrim = 0
restokroti = 0
rstokmilo = 0
esp8266.init(SerialPin.P16, SerialPin.P15, BaudRate.BAUD_RATE115200)
if esp8266.is_esp8266_initialized():
    basic.show_icon(IconNames.HEART)
else:
    basic.show_icon(IconNames.NO)
esp8266.connect_wi_fi("Yfi", "aiysh342")
if esp8266.is_wifi_connected():
    basic.show_icon(IconNames.HEART)
else:
    basic.show_icon(IconNames.CONFUSED)
stokmilo = 20
stokaiskrim = 20
stokroti = 20
stock_mac = 30
rstokmilo = 0
restokroti = 0
restokaiskrim = 0
rstok_mac = 0
jum3 = 0
jum2 = 0
jum1 = 0
jum4 = 0
pendapatan = 0
milo = 3
aiskrim = 4
roti = 2
Macaroni = 5
huskylens.init_i2c()
huskylens.init_mode(protocolAlgorithm.ALGORITHM_TAG_RECOGNITION)

def on_forever():
    global stokroti, restokroti, stokmilo, rstokmilo, stokaiskrim, restokaiskrim, stock_mac, rstok_mac
    if stokroti <= 0:
        stokroti += 20
        restokroti += 1
    if stokmilo <= 0:
        stokmilo += 30
        rstokmilo += 1
    if stokaiskrim <= 0:
        stokaiskrim += 20
        restokaiskrim += 1
    if stock_mac <= 0:
        stock_mac += 20
        rstok_mac += 1
basic.forever(on_forever)
