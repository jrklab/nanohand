#ifndef _WRIST_H
#define _WRIST_H

#define ID_WRIST        11
#define FORWARDS_WRIST  350
#define BACK_WRIST      700


#include "SCServo.h"

class Wrist {
    public:             
        Wrist(); 
        Wrist(SCServo&); 
        int curl(float, int);
        int wiggle(float, int);

        int get_temp();
        int get_load();
        float get_pos();

    private:
        // left = away from thumbs
        int curl_id; 
        int forwards;
        int back;
        SCServo servos;
};

#endif
