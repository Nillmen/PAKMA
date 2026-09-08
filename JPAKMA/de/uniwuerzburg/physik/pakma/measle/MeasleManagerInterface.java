//
//  MeasleManagerInterface.java
//  jpakma
//
//  Created by Stefan Sch�nberger on Fri Feb 06 2004.
//  Copyright (c) 2004 Stefan Sch�nberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.measle;

import java.util.*;

public interface MeasleManagerInterface {
    public void setupMeasurement();
    public void tidyupMeasurement();
    public boolean defineMeasurement( Vector channels );
    public boolean startMeasurement( double ms, int samples );
    public boolean startMeasurement( double ms );
    public boolean stopMeasurement();
    public double[] getMeasurement();
    public Vector getChannelNames();
    public Vector getAllChannelNames();
}
