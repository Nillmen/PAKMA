//
//  DevSetupPanel.java
//  jpakma
//
//  Created by Stefan Sch�nberger on Mon Mar 03 2003.
//  Copyright (c) 2003 __MyCompanyName__. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.measle;

import javax.swing.*;
import de.uniwuerzburg.physik.pakma.measle.util.*;

public class DevSetupPanel extends JPanel implements OscilloscopeDataSource {
    protected MeasleControlCenter controlcenter = null;

    public DevSetupPanel( MeasleControlCenter mcc ) {
        controlcenter = mcc;
    }

    public double getCurrentValueForOscilloscope( long time ) {
        return 0.0;
    }

    public void loadSettings() {
    }

    public void saveSettings() {
    }

    public void setup() {
    }

    public void tidyup() {
    }
    
    public String getTitle() {
        return "";
    }
}    
