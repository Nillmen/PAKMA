package de.uniwuerzburg.physik.pakma.gui.command;

import java.util.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;


/**
 * Describe class <code>DeleteWidgetCommand</code> here.
 *
 * @version $Revision: 1.8 $
 * @see Command
 **/

public class ClearWidgetsCommand extends Command {
    private Document doc;
    private String id;
    private WidgetModel[] models = null;

    public ClearWidgetsCommand( Document doc, String panelID ) {
        this.doc = doc;
        this.id = panelID;
    }

    protected void doIt() {
        Vector tmp = new Vector();
        Iterator i = doc.getIterator();
        while ( i.hasNext() ) {
            String name = i.next().toString();
            Model m = doc.get( name );
            if ( m instanceof WidgetModel ) {
                WidgetModel wm = (WidgetModel)m;
                String pid = wm.getPanelID();
                try {
                    if ( (pid!=null && pid.equals( id )) || id==null )
                        tmp.add( m );
                } catch ( Exception e ) {
                }
            }
        }

        models = new WidgetModel[tmp.size()];
        for ( int idx=0; idx<models.length; idx++ )
            models[idx] = (WidgetModel)tmp.get( idx );
        Arrays.sort( models, new PrecedenceComparator() );

        for ( int idx=models.length-1; idx>=0; idx-- ) {
            doc.remove( models[idx] );
        }
    }

    protected void undoIt() {
        if ( models!=null ) {
            doc.beginTransaction();
            try {
                doc.fireChangeEvent( null );
                for ( int idx=0; idx<models.length; idx++ ) {
                    doc.put( models[idx] );
                }
            } finally {
                doc.endTransaction();
            }
        }
    }

    public String getDescription() {
        return "Clear widgets";
    }

    // Komparatorklasse zum Sortieren nach Erstellungsvorrang
    private static class PrecedenceComparator implements Comparator {
        public int compare( Object o1, Object o2 ) {
            int z1 = getWidgetPrecedence( (WidgetModel)o1 );
            int z2 = getWidgetPrecedence( (WidgetModel)o2 );
            if ( z1<z2 )
                return -1;
            else if ( z1>z2 )
                return 1;
            else
                return 0;
        }

        private int getWidgetPrecedence( WidgetModel model ) {
            return WidgetFactory.getPrecedence( model.getClassName() );
        }
        
        public boolean equals( Object obj ) {
            return this==obj;
        }
    }
}

