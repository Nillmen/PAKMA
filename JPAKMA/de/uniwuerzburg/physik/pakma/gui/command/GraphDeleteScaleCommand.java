package de.uniwuerzburg.physik.pakma.gui.command;

import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.graphwidget.*;
import de.uniwuerzburg.physik.pakma.model.*;

/**
 * Dieses Command l�scht im model des GraphWidget
 * den Eintrag f�r eine Skala und verschiebt die
 * dahinterliegenden entsprechend.
 *
 * @version $Revision: 1.2 $
 * @see Command
 **/

public class GraphDeleteScaleCommand extends Command {
    private WidgetModel model;
    private int index;

    public GraphDeleteScaleCommand( WidgetModel model, int index ) {
        this.model = model;
        this.index = index;
    }

    protected void doIt() {
    	int num = model.getInt( GraphWidget.NUM_SCALES );
    	String id;
    	String idNext;
    	String name;
    	model.beginTransaction();
    	for ( int i=index; i<num-1; i++ ) {
    		//Werte vom n�chsten in diesen schreiben:
    		id = GraphWidget.ATTR_SCALES + i + GraphWidget.INFIX;
    		idNext = GraphWidget.ATTR_SCALES + (i+1) + GraphWidget.INFIX;
    		name = model.getString( idNext + GraphScale.ATTR_NAME );
    		if ( name.equals( GraphWidget.ATTR_SCALES + (i+2) ) ) name = GraphWidget.ATTR_SCALES + (i+1);
    		model.setString( id + GraphScale.ATTR_NAME, name );
    		//Achsen:
    	        model.setInt( id+GraphScale.ATTR_POS_XACHSE, model.getInt( idNext+GraphScale.ATTR_POS_XACHSE ) );
    	        model.setInt( id+GraphScale.ATTR_POS_YACHSE, model.getInt( idNext+GraphScale.ATTR_POS_YACHSE ) );
    	        model.setInt( id+GraphScale.ATTR_SCHRIFT_XACHSE, model.getInt( idNext+GraphScale.ATTR_SCHRIFT_XACHSE ) );
    	        model.setInt( id+GraphScale.ATTR_SCHRIFT_YACHSE, model.getInt( idNext+GraphScale.ATTR_SCHRIFT_YACHSE ) );
    	        model.setDouble( id+GraphScale.ATTR_X_STEP, model.getDouble( idNext+GraphScale.ATTR_X_STEP ) );
    	        model.setDouble( id+GraphScale.ATTR_Y_STEP, model.getDouble( idNext+GraphScale.ATTR_Y_STEP ) );
    	        //Achsenendpunkte:
    	        model.setDouble( id+GraphScale.ATTR_X_MIN, model.getDouble( idNext+GraphScale.ATTR_X_MIN ) );
    	        model.setDouble( id+GraphScale.ATTR_Y_MIN, model.getDouble( idNext+GraphScale.ATTR_Y_MIN ) );
    	        model.setDouble( id+GraphScale.ATTR_X_MAX, model.getDouble( idNext+GraphScale.ATTR_X_MAX ) );
    	        model.setDouble( id+GraphScale.ATTR_Y_MAX, model.getDouble( idNext+GraphScale.ATTR_Y_MAX ) );
    	        //Farben:
    	        model.setColor( id+GraphScale.ATTR_COLOR_AXIS, model.getColor( idNext+GraphScale.ATTR_COLOR_AXIS ) );
    	        model.setColor( id+GraphScale.ATTR_COLOR_GRID, model.getColor( idNext+GraphScale.ATTR_COLOR_GRID ) );
    	        model.setColor( id+GraphScale.ATTR_COLOR_TEXT, model.getColor( idNext+GraphScale.ATTR_COLOR_TEXT ) );
    	        //Schalter:
    	        model.setInt( id+GraphScale.ATTR_GRID_ON, model.getInt( idNext+GraphScale.ATTR_GRID_ON ) );
    	        model.setInt( id+GraphScale.ATTR_GENTLEGRID_ON, model.getInt( idNext+GraphScale.ATTR_GENTLEGRID_ON ) );
    	        model.setInt( id+GraphScale.ATTR_AUTOMARGIN_ON, model.getInt( idNext+GraphScale.ATTR_AUTOMARGIN_ON ) );
    	        model.setInt( id+GraphScale.ATTR_SHOWMARGINS_ON, model.getInt( idNext+GraphScale.ATTR_SHOWMARGINS_ON ) );
    	        model.setInt( id+GraphScale.ATTR_SCINOT_ON, model.getInt( idNext+GraphScale.ATTR_SCINOT_ON ) );
    	        //Gitterweite:
    	        model.setInt( id+GraphScale.ATTR_GRID_WIDTH, model.getInt( idNext+GraphScale.ATTR_GRID_WIDTH ) );
                model.setInt( id+GraphScale.ATTR_GRID_HEIGHT, model.getInt( idNext+GraphScale.ATTR_GRID_HEIGHT ) );
    		}
    	//Letzten l�schen:
    	id = GraphWidget.ATTR_SCALES + (num-1) + GraphWidget.INFIX;
    	model.remove( id + GraphScale.ATTR_NAME );
    	model.remove( id+GraphScale.ATTR_POS_XACHSE );
    	model.remove( id+GraphScale.ATTR_POS_YACHSE );
    	model.remove( id+GraphScale.ATTR_SCHRIFT_XACHSE );
    	model.remove( id+GraphScale.ATTR_SCHRIFT_YACHSE );
    	model.remove( id+GraphScale.ATTR_X_STEP );
    	model.remove( id+GraphScale.ATTR_Y_STEP );
    	model.remove( id+GraphScale.ATTR_X_MIN );
    	model.remove( id+GraphScale.ATTR_Y_MIN );
    	model.remove( id+GraphScale.ATTR_X_MAX );
    	model.remove( id+GraphScale.ATTR_Y_MAX );
    	model.remove( id+GraphScale.ATTR_COLOR_AXIS );
    	model.remove( id+GraphScale.ATTR_COLOR_GRID );
    	model.remove( id+GraphScale.ATTR_COLOR_TEXT );
    	model.remove( id+GraphScale.ATTR_GRID_ON );
    	model.remove( id+GraphScale.ATTR_GENTLEGRID_ON );
    	model.remove( id+GraphScale.ATTR_AUTOMARGIN_ON );
    	model.remove( id+GraphScale.ATTR_SHOWMARGINS_ON );
    	model.remove( id+GraphScale.ATTR_SCINOT_ON );
    	model.remove( id+GraphScale.ATTR_GRID_WIDTH );
        model.remove( id+GraphScale.ATTR_GRID_HEIGHT );    	
    	model.setInt( GraphWidget.NUM_SCALES, num-1 );
    	//Models aller Kurven, die die gel�schte Skala
    	//referenziert haben, auf idle (attachedScale=-1) setzen.
    	int numc = model.getInt( GraphWidget.NUM_CURVES );
    	for ( int i=0; i<numc; i++ ) {
    		id = GraphWidget.ATTR_CURVES + i + GraphWidget.INFIX;
    		if ( model.getInt( id + GraphCurve.ATTR_ATTACHED_SCALE ) >= num - 1 ) {
    			model.setInt( id + GraphCurve.ATTR_ATTACHED_SCALE, -1 );
    			}
    		}
    	model.endTransaction();
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "delete a scale";
    }
}
