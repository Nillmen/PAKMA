package de.uniwuerzburg.physik.pakma.gui.command;

import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.graphwidget.*;
import de.uniwuerzburg.physik.pakma.model.*;

/**
 *
 * Dieses Command l�scht die Messdaten aller Kurven
 * eines GraphWidget - d.h. nur die Punkte werden
 * geloescht, nicht die Kurvenobjekte und ihre Eigenschaften.
 *
 * @version $Revision: 1.3 $
 * @see Command
 **/

public class GraphClearAllCommand extends Command {
    private WidgetModel model;
    private Command[] clear = null;

    public GraphClearAllCommand( WidgetModel model ) {
        this.model = model;
    }

    protected void doIt() {
        if ( clear==null )
            clear = new Command[GraphWidget.NUMBER_OF_CURVES];
        for ( int i=0; i<GraphWidget.NUMBER_OF_CURVES; i++ ) {
            clear[i] = new GraphClearCommand( model, i );
            clear[i].execute( null ); 
        }
    }

    protected void undoIt() {
        if ( clear!=null ) {
            for ( int i=0; i<clear.length; i++ ) {
                ((Command)clear[i]).execute( null ); 
            }
            clear = null;
        }
    }

    public String getDescription() {
        return "clear all graphs";
    }
}
