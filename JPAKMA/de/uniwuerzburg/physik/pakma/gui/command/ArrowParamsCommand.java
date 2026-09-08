package de.uniwuerzburg.physik.pakma.gui.command;


import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;


/**
 * ParamSpringCommand
 *
 * Schreibt Breite und Segmentanzahl von SpringWidget ins Model
 *
 *
 * zuletzt bearbeitet von M. Suleder 22.02.2001
 * @version $Revision: 1.4 $
 * @see Command, ArrowWidgetCommand
 **/

public class ArrowParamsCommand extends Command {
    private WidgetModel model;
    private Double breadth;
    private Integer segs;

    public ArrowParamsCommand( WidgetModel model,
                               Double breadth, Integer segs ) {
        this.model = model;
	this.breadth = breadth;
	this.segs = segs;
    }

    protected void doIt() {
    	if ( (breadth != null) || (segs != null) ) {
            model.beginTransaction();
            if ( breadth != null )
                model.setDouble( ArrowWidget.ATTR_BREADTH, breadth.doubleValue() );
            if ( segs != null )
                model.setInt( SpringWidget.ATTR_SEGMENTS, segs.intValue() );
            model.endTransaction();
        }
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "edit segments/breadth of SpringWidget";
    }
}


