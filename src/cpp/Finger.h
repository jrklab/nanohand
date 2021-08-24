#ifndef _FINGER_H
#define _FINGER_H


// the bellow values need to be updated for each hand to match the noted down position values
#define ID_PINKY_WIGGLE  1
#define LEFT_PINKY       493
#define RIGHT_PINKY      343
#define ID_PINKY_CURL    2
#define OUT_PINKY        30
#define IN_PINKY         877
// ring
#define ID_RING_WIGGLE   3
#define LEFT_RING        555
#define RIGHT_RING       405
#define ID_RING_CURL     4
#define OUT_RING         160
#define IN_RING          1023
// middle
#define ID_MIDDLE_WIGGLE 5
#define LEFT_MIDDLE      630
#define RIGHT_MIDDLE     472
#define ID_MIDDLE_CURL   6
#define OUT_MIDDLE       1023
#define IN_MIDDLE        160
// index
#define ID_INDEX_WIGGLE  7
#define LEFT_INDEX       590
#define RIGHT_INDEX      450
#define ID_INDEX_CURL    8
#define OUT_INDEX        780
#define IN_INDEX         0
// thumb // todo I may want to move the thumb to its own class
#define ID_THUMB_WIGGLE  9
#define LEFT_THUMB       798
#define RIGHT_THUMB      435
#define ID_THUMB_CURL    10
#define OUT_THUMB        220
#define IN_THUMB         789


#include "SCServo.h"

enum class Fingers_Enum {
    THUMB,
    INDEX,
    MIDDLE,
    RING,
    PINKY
};

class Finger {
    public:             
        Finger(); // never called but needed by the compiler, 
        Finger(SCServo&, Fingers_Enum); 
        int curl(float, int);
        int wiggle(float, int);
        int get_curl_temp();
        int get_wiggle_temp();

        int get_curl_load();
        int get_wiggle_load();

        float get_curl_pos();
        float get_wiggle_pos();

    private:
        // left = away from thumbs
        int curl_id; 
        int out;
        int in;
        int wiggle_id;
        int left;
        int right;
        SCServo servos;
};

#endif
