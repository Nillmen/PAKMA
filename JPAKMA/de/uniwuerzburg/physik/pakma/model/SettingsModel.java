package de.uniwuerzburg.physik.pakma.model;

/**
 * Model zur Speicherung der Projektoptionen
 **/
public class SettingsModel extends WidgetModel {
    public final static String MODEL_SETTINGS = "__SETTINGS__";

    public final static String ATTR_CORE_PROGRAM_OPTION = "coreProgramOption";
    public final static String ATTR_TIME_STEP = "coreTimeStep";
    public final static String ATTR_START_TIME = "coreStartTime";
    public final static String ATTR_END_TIME = "coreEndTime";
    public final static String ATTR_CORE_TIME_SPEED_UP = "coreTimeSpeedUp";
    public final static String ATTR_PSEUDO_OPTION = "corePseudoOption";
    public final static String ATTR_STEPS_OPTION = "coreStepsOption";
    public final static String ATTR_STEPS = "coreSteps";
    public final static String ATTR_BREAK_OPTION = "coreBreakOption";
    public final static String ATTR_BREAK_CONDITION = "coreBreakCondition";
    public final static String ATTR_IMPLICIT_VARIABLE = "implicitVariable";

    public final static String ATTR_STAMP_STEP = "stampStep";
    public final static String ATTR_STAMP_CLEAR = "stampClear";
    public final static String ATTR_AUTO_SCRIPT = "autoScript";
    public final static String ATTR_AUTO_START = "autoRun";

    public final static String ATTR_SETUP_SCRIPT = "setupScript";
    public final static String ATTR_UPDATE_SCRIPT = "updateScript";
    public final static String ATTR_TIDYUP_SCRIPT = "tidyupScript";
    public final static String ATTR_SUBS_SCRIPT = "subsScript";

    public final static String ATTR_CANVAS_SIZE = "canvasSize";
    public final static String ATTR_FRAME_SIZE = "frameSize";
    public final static String ATTR_RESTORE_FRAME_SIZE = "restoreFrameSize";

    public final static String ATTR_RUN_LOOP = "loopMode";
    public final static String ATTR_MODEL_IN_ANIMATION = "modelInAnimation";

    public SettingsModel( Document doc ) {
        super( doc, MODEL_SETTINGS );
        setInt( ATTR_CORE_PROGRAM_OPTION, 0 );
        setInt( ATTR_PSEUDO_OPTION, 0 );
        setString( ATTR_START_TIME, "0.0" );
        setString( ATTR_TIME_STEP, "0.1" );
        setString( ATTR_END_TIME, "20.0" );
        setString( ATTR_CORE_TIME_SPEED_UP, "1.0" );
        setString( ATTR_STEPS, "10" );
        setInt( ATTR_STEPS_OPTION, 0 );
        setInt( ATTR_BREAK_OPTION, 0 );
        setString( ATTR_BREAK_CONDITION, "" );
        setString( ATTR_IMPLICIT_VARIABLE, "t" );
        setInt( ATTR_STAMP_STEP, 10 );
    }
}
