package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.util.Iterator;
import java.util.Vector;

import javax.swing.JComboBox;
import javax.swing.JPanel;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;


public class CoordinateSystemSheet extends PropertyDialogSheet
{
    private final static String SCREEN_COORD = LT( "Screen coordinates" );
    private JComboBox cbCoord;

    public CoordinateSystemSheet( PropertyDialog owner, String title ){
        super( owner, title );
        setLayout( new TableLayout( "f", 10 ) );
    
        cbCoord = new JComboBox( getComboBoxVector() );
        cbCoord.setMaximumRowCount( 3 );

        JPanel pCombo = createSubPanel( LT( "Attached coordinate system" ) );
        pCombo.setLayout( new TableLayout( "f", 10 ) );
        pCombo.add( cbCoord );

        add( pCombo );
    }

    public void loadProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        String cs = wm.getString( AnimWidgetBase.ATTR_COORDSYS );
        int idx = wm.getInt( AnimWidgetBase.ATTR_COORDSYS_IDX, -1 );
        String cs1 = idx>=0?(cs+":Scale"+idx):cs;
        cbCoord.setSelectedIndex( 0 );
        cbCoord.setSelectedItem( cs );
        cbCoord.setSelectedItem( cs1 );
    }

    public void saveProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
	
        try {
            wm.beginTransaction();
            String s = (String)cbCoord.getSelectedItem();
            if ( s.equals( SCREEN_COORD ) ) {
                wm.remove( AnimWidgetBase.ATTR_COORDSYS );
                wm.remove( AnimWidgetBase.ATTR_COORDSYS_IDX );
            } else {
                int i = s.lastIndexOf( ":Scale" );
                if ( i>0 ) {
                    String sidx = s.substring( i+6 );
                    s = s.substring( 0, i );
                    wm.setInt( AnimWidgetBase.ATTR_COORDSYS_IDX,
                               Integer.parseInt( sidx ) );
                } else {
                    wm.remove( AnimWidgetBase.ATTR_COORDSYS_IDX );
                }
                wm.setString( AnimWidgetBase.ATTR_COORDSYS, s );
            }
        } finally {
            wm.endTransaction();
        }
    }

    private Vector getComboBoxVector () {
        Vector v = new Vector();
        v.addElement( SCREEN_COORD );
        Model model = getOwner().getModel();
        Document doc = model.getDocument();
        Iterator i = doc.getIterator();
        while ( i.hasNext() ) {
            String key = (String)i.next();
            Model m = doc.get( key );
            if ( !(m instanceof WidgetModel) )
                continue;
            WidgetModel wm = (WidgetModel)m;
            Widget w = WidgetFactory.getPrototype( wm.getClassName() );
            if ( w instanceof CoordinateSystem )  {
                Vector tmp = ((CoordinateSystem)w).getCoordinateSystems( wm );
                if ( tmp!=null ) {
                    for ( int idx=0; idx<tmp.size(); idx++ )
                        v.addElement( tmp.elementAt( idx ) );
                }
            }
        }				
        return v;
    }
}
