//
//  OscilloscopeDataSource.java
//
//  Created by Stefan Schoenberger on Thu Feb 27 2003.
//  Copyright (c) 2003 Stefan Schoenberger <sschoen@sigma.de>.
//  All rights reserved.
//

package de.uniwuerzburg.physik.pakma.measle.util;

public interface OscilloscopeDataSource {
    public double getCurrentValueForOscilloscope( long time );
}
