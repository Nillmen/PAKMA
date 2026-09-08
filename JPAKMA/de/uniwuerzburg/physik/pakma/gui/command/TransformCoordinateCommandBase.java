package de.uniwuerzburg.physik.pakma.gui.command;

import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;


/**
 * Basis f�r alle Commands, die eine
 * Koordinatentransformation beinhalten k�nnen.
 *
 * Die Transformation sollte den Anspr�chen entsprechend am
 * Anfang von doIt() durchgef�hrt werden.
 *
 * WICHTIG:
 * Bei Commands, die zur Entwurfszeit von einem Controller
 * aufgerufen werden, sollte man dort auf jeden Fall
 * setTrafo(false)
 * setzen, denn beim Verschieben oder Verzerren von Objekten
 * auf dem Bildschirm soll ja auf jeden Fall das Bildschirm-
 * koordinatensystem g�ltig sein !
 *
 * @version $Revision: 1.5 $
 * @see Command
 **/

public class TransformCoordinateCommandBase extends Command {
    protected WidgetModel model;
    protected CoordinateTransform trafo;
    protected boolean hasTrafo;

    public TransformCoordinateCommandBase( WidgetModel model ) {
        this.model = model;
        trafo = new CoordinateTransform( model );
        hasTrafo = trafo.hasTransformation();
    }

    public void setTrafo( boolean b ) {
        hasTrafo = b && trafo.hasTransformation();
    }

    public boolean hasTrafo() {
        return hasTrafo;
    }

    public CoordinateTransform getTrafo() {
    	return trafo;
    }

    protected void doIt() {
    }

    protected void undoIt() {
    }

    public String getDescription() {
        return "Base for commands containing coord-trafo";
    }
}
