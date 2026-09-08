package de.uniwuerzburg.physik.pakma.gui.command;

import java.awt.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.graphwidget.*;
import de.uniwuerzburg.physik.pakma.model.*;

/**
 *
 * Dieses Command legt im model des GraphWidget
 * den Eintrag f�r einen neuen Graph an.
 * Der Graph muss mit einer vorhanden Skala verkn�pft werden.
 *
 *
 * @version $Revision: 1.5 $
 * @see Command
 **/

public class GraphCreateCurveCommand extends Command {
    private WidgetModel model;
    private int scale;

    public GraphCreateCurveCommand( WidgetModel model, int scale ) {
        this.model = model;
        this.scale = scale;
    }

    protected void doIt() {
    	int nums = model.getInt( GraphWidget.NUM_SCALES );
    	int numc = model.getInt( GraphWidget.NUM_CURVES );
    	if ( nums<=0 ) {
    		System.err.println( "at least 1 scale must exist" );
    		return;
        }
    	if ( scale<0 || scale>=nums )
            scale = 0;
    	String id = new String( GraphWidget.ATTR_CURVES+numc+GraphWidget.INFIX );
        numc++;
        //System.out.println( ""+numc+" Graphen im model" );
        model.beginTransaction();
        try {
            model.setInt( GraphWidget.NUM_CURVES, numc );
            //Die wichtigste Eigenschaft ist
            //die Skala, zu der die Kurve geh�rt:
            model.setInt( id+GraphCurve.ATTR_ATTACHED_SCALE, scale );
            //Hier werden alle Eigenschaften der neuen Kurve
            //mit Standardwerten belegt:
    	    model.setString( id+GraphCurve.ATTR_NAME, GraphWidget.ATTR_CURVES+numc );
            model.setColor( id+GraphCurve.ATTR_LINES_COLOR, Color.pink );
            model.setColor( id+GraphCurve.ATTR_POINT_COLOR, Color.red );
            model.setInt( id+GraphCurve.ATTR_LINES_ON, 1 );
            model.setInt( id+GraphCurve.ATTR_POINT_SHAPE, CurvePainter.SHAPE_CIRCLE_OUTLINED );
        } finally {
            model.endTransaction();
        }
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "create a new curve";
    }
}
