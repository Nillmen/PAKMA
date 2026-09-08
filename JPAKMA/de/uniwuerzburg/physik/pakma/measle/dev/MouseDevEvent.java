//
//  MouseDevEvent.java
//  jpakma
//
//  Created by Stefan Sch�nberger on Fri Jul 25 2003.
//  Copyright (c) 2003 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.measle.dev;


public class MouseDevEvent {
    private int x, y;
    private int sx, sy;
    private long time;

    public MouseDevEvent( int x, int y, int sx, int sy, long time ) {
        this.x = x;
        this.y = y;
        this.sx = sx;
        this.sy = sy;
        this.time = time;
    }

    public int getPosX() {
        return x;
    }

    public int getPosY() {
        return y;
    }

    public int getSumX() {
        return sx;
    }

    public int getSumY() {
        return sy;
    }

    public long getTime() {
        return time;
    }

    public String toString() {
        return x+"/"+y+"("+sx+"/"+sy+")";
    }
}
