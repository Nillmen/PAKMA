package de.uniwuerzburg.physik.pakma.gui.command;

import java.awt.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.graphwidget.*;
import de.uniwuerzburg.physik.pakma.model.*;

/**
 *
 * Dieses Command legt im model des GraphWidget
 * den Eintrag f�r eine neue Skala an.
 *
 *
 * @version $Revision: 1.4 $
 * @see Command
 **/

public class GraphCreateScaleCommand extends Command {
    private WidgetModel model;

    public GraphCreateScaleCommand( WidgetModel model ) {
        this.model = model;
    }

    protected void doIt() {
    	int num = model.getInt( GraphWidget.NUM_SCALES );
    	String id = new String( GraphWidget.ATTR_SCALES+num+GraphWidget.INFIX );
    	num++;
    	model.beginTransaction();
        try {
    	    model.setInt( GraphWidget.NUM_SCALES, num );
    	    //Hier werden alle Eigenschaften der neuen Skala
    	    //mit Standardwerten belegt:
    	    //Name:
    	    model.setString( id+GraphScale.ATTR_NAME, GraphWidget.ATTR_SCALES + num );
    	    //Achsen:
    	    model.setInt( id+GraphScale.ATTR_POS_XACHSE, GraphScale.POS_XACHSE_NULLPKT );
    	    model.setInt( id+GraphScale.ATTR_POS_YACHSE, GraphScale.POS_YACHSE_NULLPKT );
    	    model.setInt( id+GraphScale.ATTR_SCHRIFT_XACHSE, GraphScale.SCHRIFT_XACHSE_UNTEN );
    	    model.setInt( id+GraphScale.ATTR_SCHRIFT_YACHSE, GraphScale.SCHRIFT_YACHSE_LINKS );
    	    model.setDouble( id+GraphScale.ATTR_X_STEP, 0.0 );
    	    model.setDouble( id+GraphScale.ATTR_Y_STEP, 0.0 );
    	    //Achsenendpunkte:
    	    model.setDouble( id+GraphScale.ATTR_X_MIN, -100.0 );
    	    model.setDouble( id+GraphScale.ATTR_Y_MIN, -100.0 );
    	    model.setDouble( id+GraphScale.ATTR_X_MAX, 100.0 );
    	    model.setDouble( id+GraphScale.ATTR_Y_MAX, 100.0 );
    	    //Farben:
    	    model.setColor( id+GraphScale.ATTR_COLOR_AXIS, Color.blue );
    	    model.setColor( id+GraphScale.ATTR_COLOR_GRID, Color.darkGray );
    	    model.setColor( id+GraphScale.ATTR_COLOR_TEXT, Color.blue );
    	    //Schalter:
    	    model.setInt( id+GraphScale.ATTR_GRID_ON, 0 );
    	    model.setInt( id+GraphScale.ATTR_GENTLEGRID_ON, 0 );
    	    model.setInt( id+GraphScale.ATTR_AUTOMARGIN_ON, 1 );
    	    model.setInt( id+GraphScale.ATTR_SHOWMARGINS_ON, 0 );
    	    model.setInt( id+GraphScale.ATTR_SCINOT_ON, 0 );
    	    //Gitterweite:
    	    model.setInt( id+GraphScale.ATTR_GRID_WIDTH, 10 );
            model.setInt( id+GraphScale.ATTR_GRID_HEIGHT, 10 );
        } finally {
            model.endTransaction();
        }
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "create a new scale";
    }
}
