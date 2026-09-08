//
//  ModelParameters.java
//  jpakma
//
//  Copyright (c) 2002 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.pme;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.TextAreaWidget;


public class ModelParameters {
    public int coreProgramOption = 0;
    public String breakConditionString = "true";
    public String endString = "0.0";
    public String integratorStep = "0.0";
    public String integratorStart = "0.0";
    public String integratorSpeedUp = "0.0";
    public boolean stepsOption = false;
    public String outputTrigger = "0";
    public String integrator = "";
    public String numberFormat = null;

    public static final String ANIMATION_SUB = "updateAnimation";
    public static final String SETUP_SUB = "setupAnimation";
    public static final String TIDYUP_SUB = "tidyupAnimation";
    public static final String E_SUFFIX = "Old";
    public static final String EE_SUFFIX = "Old";
    public static final String RK_SUFFIX = "RK";
    public static final String DOUBLE_UNDERSCORE = "__";
    public static final String OUTPUT_COUNTER = "Index__";
    public static final String NEWLINE = "\n";

    public ModelParameters( WidgetModel settings ) {
        coreProgramOption = settings.getInt( SettingsModel.ATTR_CORE_PROGRAM_OPTION );
        integrator = settings.getString( SettingsModel.ATTR_IMPLICIT_VARIABLE, "t" );
        integratorStep = settings.getString( SettingsModel.ATTR_TIME_STEP, "0.1" );
        integratorStart = settings.getString( SettingsModel.ATTR_START_TIME, "0.0" );
        integratorSpeedUp = settings.getString( SettingsModel.ATTR_CORE_TIME_SPEED_UP, "1.0" );
        numberFormat = settings.getString( TextAreaWidget.ATTR_NUMBER_FORMAT, null );
        
        boolean endlessPrj = settings.getBoolean( "endless" );

        if ( settings.getInt( SettingsModel.ATTR_STEPS_OPTION ) == 1 ) {
            stepsOption = true;
            outputTrigger = settings.getString( SettingsModel.ATTR_STEPS );
        } else
            stepsOption = false;

        if ( settings.getInt( SettingsModel.ATTR_BREAK_OPTION ) == 0 ) {
            breakConditionString = integrator+" > "+integrator+"Ende";
            endString = settings.getString( SettingsModel.ATTR_END_TIME,
                                            "20" );
        } else
            breakConditionString = settings.getString( SettingsModel.ATTR_BREAK_CONDITION );
    }
}
