package de.uniwuerzburg.physik.pakma.gui.command;

import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;
import de.uniwuerzburg.physik.pakma.gui.widget.graphwidget.*;
import de.uniwuerzburg.physik.pakma.model.*;


/**
 * Dieses Command l�scht im model des GraphWidget
 * den Eintrag f�r einen Graphen und verschiebt die
 * dahinterliegenden entsprechend.
 *
 * @version $Revision: 1.3 $
 * @see Command
 **/

public class GraphDeleteCurveCommand extends Command {
    private WidgetModel model;
    private int index;

    public GraphDeleteCurveCommand( WidgetModel model, int index ) {
        this.model = model;
        this.index = index;
    }

    protected void doIt() {
    	int num = model.getInt( GraphWidget.NUM_CURVES );
    	String id;
    	String idNext;
    	String name;
    	String xfunc;
    	String yfunc;
    	model.beginTransaction();
    	for ( int i=index; i<num-1; i++ ) {
    		//Werte vom n�chsten in diesen schreiben:
    		id = GraphWidget.ATTR_CURVES + i + GraphWidget.INFIX;
    		idNext = GraphWidget.ATTR_CURVES + (i+1) + GraphWidget.INFIX;
    		name = model.getString( idNext + GraphCurve.ATTR_NAME );
    		if ( name.equals( GraphWidget.ATTR_CURVES + (i+2) ) ) name = GraphWidget.ATTR_CURVES + (i+1);
    		model.setString( id + GraphCurve.ATTR_NAME, name );
    		model.setInt( id+GraphCurve.ATTR_ATTACHED_SCALE, model.getInt( idNext+GraphCurve.ATTR_ATTACHED_SCALE ) );
	        model.setColor( id+GraphCurve.ATTR_LINES_COLOR, model.getColor( idNext+GraphCurve.ATTR_LINES_COLOR ) );
	        model.setColor( id+GraphCurve.ATTR_POINT_COLOR, model.getColor( idNext+GraphCurve.ATTR_POINT_COLOR ) );
	        model.setInt( id+GraphCurve.ATTR_LINES_ON, model.getInt( idNext+GraphCurve.ATTR_LINES_ON ) );
	        model.setInt( id+GraphCurve.ATTR_POINT_SHAPE, model.getInt( idNext+GraphCurve.ATTR_POINT_SHAPE ) );
	        xfunc = model.getString( idNext+GraphenProperties.ATTR_TERM_XFUNC );
	        yfunc = model.getString( idNext+GraphenProperties.ATTR_TERM_YFUNC );
	        if ( xfunc != null ) model.setString( id+GraphenProperties.ATTR_TERM_XFUNC, xfunc );
	        if ( yfunc != null ) model.setString( id+GraphenProperties.ATTR_TERM_YFUNC, yfunc );
    		}
    	//Letzten l�schen:
    	id = GraphWidget.ATTR_CURVES + (num-1) + GraphWidget.INFIX;
    	model.remove( id + GraphCurve.ATTR_NAME );
    	model.remove( id+GraphCurve.ATTR_ATTACHED_SCALE );
	model.remove( id+GraphCurve.ATTR_LINES_COLOR );
	model.remove( id+GraphCurve.ATTR_POINT_COLOR );
	model.remove( id+GraphCurve.ATTR_LINES_ON );
	model.remove( id+GraphCurve.ATTR_POINT_SHAPE );
	model.remove( id+GraphenProperties.ATTR_TERM_XFUNC );
	model.remove( id+GraphenProperties.ATTR_TERM_YFUNC );
    	model.setInt( GraphWidget.NUM_CURVES, num-1 );
    	model.endTransaction();
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "delete a curve";
    }
}
