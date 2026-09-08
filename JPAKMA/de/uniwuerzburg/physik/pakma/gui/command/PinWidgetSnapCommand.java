package de.uniwuerzburg.physik.pakma.gui.command;

import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;


/**
 * PinWidgetSnapCommand
 *
 * Verbindet ein PinWidget mit einem Widget
 *
 *
 * zuletzt bearbeitet von M. Suleder 19.03.2001
 * @version $Revision: 1.7 $
 * @see Command
 **/

public class PinWidgetSnapCommand extends Command {
    private WidgetModel model;
    private String target;
    private String targetPoint;


    public PinWidgetSnapCommand( WidgetModel model,
                                 String target, String targetPoint ) {
        this.model = model;
        this.target = target;
        this.targetPoint = targetPoint;
    }
    
    protected void doIt() {
    	int num = 0;
    	if ( model.contains( PinWidget.ATTR_TARGET_COUNT ) )
            num = model.getInt( PinWidget.ATTR_TARGET_COUNT );
    	boolean canDoIt = (target != null) && (targetPoint != null);
    	//---
    	//hier wird �berpr�ft, ob derselbe Punkt schon mal angedockt wurde:
    	if ( canDoIt ) for ( int i=0; i<num; i++ ) {
            String s1 = model.getString( PinWidget.ATTR_TARGET_NAME + i );
            String s2 = model.getString( PinWidget.ATTR_TARGET_POINT + i );
            canDoIt = canDoIt && ( !target.equals(s1) || !targetPoint.equals(s2) );
        }
        //---
    	if ( canDoIt ) {
            model.beginTransaction();
            model.setString( PinWidget.ATTR_TARGET_NAME + num, target );
            model.setString( PinWidget.ATTR_TARGET_POINT + num, targetPoint );
            num++;
            model.setInt( PinWidget.ATTR_TARGET_COUNT, num );
            model.endTransaction();
            //System.out.println( "Angedockt >>> "+target+" >>> "+targetPoint );
        }
    }

    protected void undoIt() {
	//Eintrag target, targetPoint l�schen:
        int num = 0;
    	if ( model.contains( PinWidget.ATTR_TARGET_COUNT ) )
            num = model.getInt( PinWidget.ATTR_TARGET_COUNT );
        boolean canDoIt = (target != null) && (targetPoint != null);
        if ( canDoIt ) for ( int i=0; i<num; i++ ) {
            String s1 = model.getString( PinWidget.ATTR_TARGET_NAME + i );
            String s2 = model.getString( PinWidget.ATTR_TARGET_POINT + i );
            if ( target.equals(s1) && targetPoint.equals(s2) ) {
            	model.remove( PinWidget.ATTR_TARGET_NAME + i );
            	model.remove( PinWidget.ATTR_TARGET_POINT + i );
            	return;
            	}
        }
    }

    public String getDescription() {
        return "associate a target widget to the pinWidget";
    }
}


