#ifndef _HAND_H
#define _HAND_H

#include "Finger.h"
#include "Wrist.h"

class Hand {

    public:
        Hand();
        SCServo Servos;
        void setup_servos();
        int idle();
        void say_no();
//        void printCurrentPos();
//        void curlPinky();

    public:
        int curl_pinky(float, int);
        int wiggle_pinky(float, int);
        int curl_ring(float, int);
        int wiggle_ring(float, int);
        int curl_middle(float, int);
        int wiggle_middle(float, int);
        int curl_index(float, int);
        int wiggle_index(float, int);
        int curl_thumb(float, int);
        int wiggle_thumb(float, int);
        int curl_wrist(float, int);

        int curl_pinky_heat();
        int wiggle_pinky_heat();
        int curl_ring_heat();
        int wiggle_ring_heat();
        int curl_middle_heat();
        int wiggle_middle_heat();
        int curl_index_heat();
        int wiggle_index_heat();
        int curl_thumb_heat();
        int wiggle_thumb_heat();
        int wrist_heat();

        int curl_pinky_load();
        int wiggle_pinky_load();
        int curl_ring_load();
        int wiggle_ring_load();
        int curl_middle_load();
        int wiggle_middle_load();
        int curl_index_load();
        int wiggle_index_load();
        int curl_thumb_load();
        int wiggle_thumb_load();
        int wrist_load();

        float curl_pinky_pos();
        float wiggle_pinky_pos();
        float curl_ring_pos();
        float wiggle_ring_pos();
        float curl_middle_pos();
        float wiggle_middle_pos();
        float curl_index_pos();
        float wiggle_index_pos();
        float curl_thumb_pos();
        float wiggle_thumb_pos();
        float wrist_pos();

    private:
        Finger thumb;
        Finger index;
        Finger middle;
        Finger ring;
        Finger pinky;

        Wrist wrist;

};

#endif
