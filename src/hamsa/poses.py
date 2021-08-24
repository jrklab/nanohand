from time import sleep

def idle_wiggle(hand):
    hand.wiggle_middle(0.6, 100)
    hand.wiggle_pinky(0.5, 100)
    hand.wiggle_ring(.45, 100)
    hand.wiggle_index(.5, 100)

def clear_thumb(hand):
    if hand.curl_thumb_pos() < 0.2:
        hand.curl_thumb(.2, 100)
        sleep(.1)



def flick_up(hand, fingers, time):
    hand.curl_wrist(0.65, time)
    for fin in fingers:
        if fin is 'pinky':
            hand.curl_pinky(1, time)
        if fin is 'ring':
            hand.curl_ring(1, time)
        if fin is 'middle':
            hand.curl_middle(1, time)
        if fin is 'index':
            hand.curl_index(1, time)
        sleep(.1)


def fist(hand, time):
    clear_thumb(hand)
    idle_wiggle(hand)
    delay = .2
    hand.curl_pinky(0, time)
    sleep(delay)
    hand.curl_ring(0, time)
    sleep(delay)
    hand.curl_middle(0, time)
    sleep(delay)
    hand.curl_index(0, time)
    sleep(delay)
    hand.wiggle_thumb(0, time)
    sleep(.1)
    hand.curl_thumb(0.2, time)
    sleep(time/1000)

def ok(hand, time):
    clear_thumb(hand)
    idle_wiggle(hand)
    delay = .1
    flick_up(hand, ['pinky','ring','middle'], 500)
    sleep(delay)
    hand.curl_index(.25, time)
    sleep(delay)
    hand.wiggle_thumb(.6, time)
    hand.curl_thumb(.13, time)
    hand.curl_wrist(.6, 400)

def peace(hand, time):
    clear_thumb(hand)
    idle_wiggle(hand)
    delay = .1
    flick_up(hand, ['middle', 'index'], time)
    sleep(delay)
    hand.wiggle_middle(.7, 100)
    hand.wiggle_index(.3, 100)
    hand.curl_pinky(0, time)
    sleep(delay)
    hand.curl_ring(0, time)
    sleep(delay)
    hand.wiggle_thumb(.5, time)
    hand.curl_thumb(0, time)
    hand.curl_wrist(.6, 400)


def pan(hand, time):
    clear_thumb(hand)
    idle_wiggle(hand)
    delay = .1
    flick_up(hand, ['index'], time)
    sleep(delay)
    hand.curl_pinky(0, time)
    sleep(delay)
    hand.curl_ring(0, time)
    sleep(delay)
    hand.curl_middle(0, time)
    sleep(delay)
    hand.wiggle_thumb(.5, time)
    hand.curl_thumb(0, time)
    hand.curl_wrist(.6, 400)


def idle(hand, time):
    idle_wiggle(hand)
    clear_thumb(hand)
    flick_up(hand, ['pinky','ring','middle','index'], time)
    hand.wiggle_thumb(0, 100)
    hand.curl_thumb(1, time)
    sleep(.3)
    hand.curl_wrist(.6, 100)

# toto improve the bellow 3 to guarantee i get the correct pose (note I don't curl to fist every time, 
# and I don't put the thumb back
def one(hand, time):
    idle_wiggle(hand)
    clear_thumb(hand)
    flick_up(hand, ['pinky'], time)

def two(hand, time):
    idle_wiggle(hand)
    clear_thumb(hand)
    flick_up(hand, ['pinky', 'ring'], hand, time)

def three(hand, time):
    idle_wiggle(hand)
    clear_thumb(hand)
    flick_up(hand, ['pinky','ring','middle'], hand, time)

if __name__ == '__main__':
    import firmware
    from time import sleep
    hand = firmware.Hand()
    move_time = 1000
    delay = 3
    try:
        idle(hand, move_time)
        sleep(delay)
        ok(hand, move_time)
        sleep(delay)
        pan(hand, move_time)
        sleep(delay)
        fist(hand, move_time)
        sleep(delay)
        peace(hand, move_time)
        sleep(delay)
        idle(hand, move_time)
    except KeyboardInterrupt:
        idle(hand, move_time)




