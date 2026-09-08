package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.Component;

import javax.swing.ImageIcon;
import javax.swing.JComboBox;
import javax.swing.JLabel;
import javax.swing.JList;
import javax.swing.JPanel;
import javax.swing.JTextField;
import javax.swing.ListCellRenderer;

import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;


public class SimpleArrowSheet extends FusspunktSheet
{
    private JLabel lStart = new JLabel( LT( "Vector tail" ) );
    private JLabel lEnde  = new JLabel( LT( "Vector tip" ) );
    private JLabel lBreite  = new JLabel( LT( "Breadth" ) );
    private JTextField tfBreite = new JTextField();

    private JComboBox cbStart = new JComboBox( VectorWidget.getImageIconList() );
    private JComboBox cbEnde  = new JComboBox( VectorWidget.getImageIconList() );

    public SimpleArrowSheet( PropertyDialog owner, String title ) {
        super( owner, title );

        ComboBoxRenderer renderer= new ComboBoxRenderer();
        cbStart.setRenderer( renderer );
        cbStart.setMaximumRowCount( 7 );
        cbEnde.setRenderer( renderer );
        cbEnde.setMaximumRowCount( 7 );

        JPanel pExt = createSubPanel(LT("More properties:"));
        pExt.setLayout( new TableLayout ( "lf", 10 ) );
        pExt.add( lStart );
        pExt.add( cbStart );
        pExt.add( lEnde );
        pExt.add( cbEnde );
        pExt.add( lBreite );
        pExt.add( tfBreite );
        add( pExt );
    }

    public void loadProperties( Model model ) {
        super.loadProperties( model );
        WidgetModel wm = (WidgetModel)model;
        cbStart.setSelectedIndex( wm.getInt( VectorWidget.ATTR_DESIGN_FOOT ) );
        cbEnde.setSelectedIndex( wm.getInt( VectorWidget.ATTR_DESIGN_HEAD ) );
        tfBreite.setText( String.valueOf( wm.getInt( VectorWidget.ATTR_BREADTH, 10 ) ) );
    }

    public void saveProperties( Model model ) {
        super.saveProperties( model );
        WidgetModel wm = (WidgetModel)model;

        int breadth;
        try {
            breadth = Integer.parseInt( tfBreite.getText() );
        } catch ( Exception e ) {
            breadth = 1;
        }
        
        wm.beginTransaction();
        wm.setInt( VectorWidget.ATTR_DESIGN_FOOT, cbStart.getSelectedIndex() );
        wm.setInt( VectorWidget.ATTR_DESIGN_HEAD, cbEnde.getSelectedIndex() );
        wm.setInt( VectorWidget.ATTR_BREADTH, breadth );
        wm.endTransaction();
    }

    class ComboBoxRenderer extends JLabel implements ListCellRenderer {
        public ComboBoxRenderer() {
            setOpaque( true );
            setHorizontalAlignment( LEFT );
            setVerticalAlignment( CENTER );
        }

        public Component getListCellRendererComponent( JList list,
                                                       Object value,
                                                       int index,
                                                       boolean isSelected,
                                                       boolean cellHasFocus ) {
            if (isSelected) {
                setBackground( list.getSelectionBackground() );
                setForeground( list.getSelectionForeground() );
            } else {
                setBackground( list.getBackground() );
                setForeground( list.getForeground() );
            }
            ImageIcon icon = (ImageIcon)value;
            setText( icon.getDescription() );
            setIcon( icon );
            return this;
        }
    }
}
