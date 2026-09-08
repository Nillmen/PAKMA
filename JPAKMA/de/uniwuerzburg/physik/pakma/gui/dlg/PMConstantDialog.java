package de.uniwuerzburg.physik.pakma.gui.dlg;

import javax.swing.*;
import javax.swing.border.*;
import javax.swing.event.*;
import java.awt.*;
import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;


public class PMConstantDialog extends PMAbstractDialog {
    WidgetModel wm;
    private JLabel
        label1 = new JLabel( LT( "Name" ) ),
        label2 = new JLabel( LT( "Description" ) ),
        label3 = new JLabel( LT( "Value" ) ),
        label4 = new JLabel( LT( "List" )+"("+LT ( "in SI_Einheiten"+")" ) ); // !!!!
    private JTextField
        editName = new JTextField(),
        editBeschreibung = new JTextField(),
        editWert = new JTextField();
    private JPanel
        pAllgemein = new JPanel(),
        pEditFelder = new JPanel(),
        pListe = new JPanel(),
        pListButtons = new JPanel();
    private JButton
        btnAdd = new JButton( LT( "Create entry" ) ),
        btnEdit = new JButton( LT( "Change entry" ) ),
        btnDelete = new JButton( LT( "Erase entry" ) );
    private JCheckBox
        cbOutput1 = new JCheckBox( LT( "Output in animation" ) );
    private JList
        lGroessen = new JList( new DefaultListModel() );
    private JScrollPane
        spGroessenList = new JScrollPane( lGroessen );
    private GridBagConstraints
        c = new GridBagConstraints();
    private Container
        pMain = null;

    /**
     * Die Breiten- und H�henangaben im Konstruktor sind f�r die RadioButtons,
     * die die Gr��e des in JVisEdit angezeigten Symbols darstellen.
     **/
    public PMConstantDialog( int sWidth, int sHeight,
                             int mWidth, int mHeight,
                             int lWidth, int lHeight,
                             WidgetModel wm ) {
        super( sWidth, sHeight, mWidth, mHeight, lWidth, lHeight, wm );
        this.wm = wm;
        initMainPane();
        pack();
        setAllValues();
    }

    /**
     * Diese Methode erzeugt die GuiElemente auf dem Haupt-Panel.
     **/
    public void initMainPane() {
        Insets insets = new Insets( 5, 5, 0, 5 );
        pMain = this.getMainPane();
        pMain.setLayout( new BoxLayout( pMain, BoxLayout.Y_AXIS ) );
        pMain.add( pAllgemein );

        pEditFelder.setLayout( new GridBagLayout() );
        pEditFelder.add( label1,
                         new GridBagConstraints( 0, 0, 1, 1, 1.0, 0.0,
                                                 GridBagConstraints.NORTHWEST,
                                                 GridBagConstraints.HORIZONTAL,
                                                 insets, 0, 0 ) );
        pEditFelder.add( editName,
                         new GridBagConstraints( 0, 1, 1, 1, 1.0, 0.0,
                                                 GridBagConstraints.NORTHWEST,
                                                 GridBagConstraints.HORIZONTAL,
                                                 insets, 0, 0 ) );
        pEditFelder.add( label2,
                         new GridBagConstraints( 0, 2, 1, 1, 1.0, 0.0,
                                                 GridBagConstraints.NORTHWEST,
                                                 GridBagConstraints.HORIZONTAL,
                                                 insets, 0, 0 ) );
        pEditFelder.add( editBeschreibung,
                         new GridBagConstraints( 0, 3, 1, 1, 1.0, 0.0,
                                                 GridBagConstraints.NORTHWEST,
                                                 GridBagConstraints.HORIZONTAL,
                                                 insets, 0, 0 ) );
        pEditFelder.add( label3,
                         new GridBagConstraints( 0, 4, 1, 1, 1.0, 0.0,
                                                 GridBagConstraints.NORTHWEST,
                                                 GridBagConstraints.HORIZONTAL,
                                                 insets, 0, 0 ) );
        pEditFelder.add( editWert,
                         new GridBagConstraints( 0, 5, 1, 1, 1.0, 0.0,
                                                 GridBagConstraints.NORTHWEST,
                                                 GridBagConstraints.HORIZONTAL,
                                                 insets, 0, 0 ) );
        pEditFelder.add( cbOutput1,
                         new GridBagConstraints( 0, 6, 1, 1, 1.0, 0.0,
                                                 GridBagConstraints.NORTHWEST,
                                                 GridBagConstraints.HORIZONTAL,
                                                 insets, 0, 0 ) );
        pEditFelder.add( new JPanel(),
                         new GridBagConstraints( 0, 7, 1, 1, 1.0, 1.0,
                                                 GridBagConstraints.NORTHWEST,
                                                 GridBagConstraints.BOTH,
                                                 insets, 0, 0) );

        pListButtons.setLayout( new GridLayout( 3, 1, 5, 5 ) );
        pListButtons.add( btnAdd );
        pListButtons.add( btnEdit );
        pListButtons.add( btnDelete );

        pListe.setLayout( new BoxLayout( pListe, BoxLayout.Y_AXIS ) );
//        pListe.add( label4 );
//        pListe.add( Box.createVerticalStrut( 5 ) );
//        pListe.add( spGroessenList );
//	  pListe.add( Box.createVerticalStrut( 5 ) );
//        pListe.add( pListButtons );

        pAllgemein.setLayout( new GridLayout( 1, 2, 10, 10 ) );
        pAllgemein.setBorder( new TitledBorder( LT( "General properties" ) ) );
        pAllgemein.add( pEditFelder );
//        pAllgemein.add( pListe );

        // ActionListener f�r das Hinzuf�gen von Listeneintr�gen
        btnAdd.addActionListener( new ActionListener() {
            public void actionPerformed( ActionEvent e ) {
                ((DefaultListModel)lGroessen.getModel()).addElement(
                      editBeschreibung.getText() +
                      " " +
                      editName.getText() +
                      "=" +
                      editWert.getText()
                    );
            }
        });

        btnEdit.addActionListener( new ActionListener() {
            public void actionPerformed( ActionEvent e ) {
                if ( lGroessen.getSelectedIndex() > -1 ) {
                    ((DefaultListModel)lGroessen.getModel()).setElementAt(
                        editBeschreibung.getText() +
                        " " +
                        editName.getText() +
                        "=" +
                        editWert.getText(),
                        lGroessen.getSelectedIndex()
                      );
                }
            }
        });

        btnDelete.addActionListener( new ActionListener() {
            public void actionPerformed( ActionEvent e ) {
                if ( lGroessen.getSelectedIndex() > -1 ) {
                    ((DefaultListModel)lGroessen.getModel()).remove( lGroessen.getSelectedIndex() );
                    editBeschreibung.setText( "" );
                    editName.setText( "" );
                    editWert.setText( "" );
                    // Buttons deaktivieren, da kein Listenelement ausgew�hlt ist
                    btnEdit.setEnabled( false );
                    btnDelete.setEnabled( false );
                }
            }
        });

        lGroessen.addListSelectionListener( new ListSelectionListener() {
            public void valueChanged( ListSelectionEvent e ) {
                String entry = (String)lGroessen.getModel().getElementAt( lGroessen.getSelectedIndex() );
                int i = entry.indexOf( '=' );
                editWert.setText( entry.substring( i+1 ) );
                int j = entry.indexOf( ' ' );
                editName.setText( entry.substring( j+1, i ) );
                editBeschreibung.setText( entry.substring( 0, j ) );
                btnEdit.setEnabled( true );
                btnDelete.setEnabled( true );
            }
        });
    }

    /**
     * Schreibt die Werte ins Model zur�ck
     **/
    public void getAllValues() {
        wm.setDisplayName( editName.getText());
        wm.setString( PMWidget.ATTR_DESCRIPTION  , editBeschreibung.getText());
        wm.setString( PMWidget.ATTR_FORMULA, editWert.getText());
        wm.setInt( PMWidget.ATTR_ANIMATION_VISIBLE , cbOutput1.isSelected() ? 1 : 0);
        if ( rbSizeSmall.isSelected() == true )
            model.setInt( PMWidget.ATTR_SYMBOL_SIZE , 0 );
        else if ( rbSizeMedium.isSelected() == true )
            model.setInt( PMWidget.ATTR_SYMBOL_SIZE , 1 );
        else if ( rbSizeLarge.isSelected() == true )
            model.setInt( PMWidget.ATTR_SYMBOL_SIZE , 2 );
        widgetUpdate ( wm );
    }

    /**
     * Liest die Werte aus dem Model und weist sie den GuiElementen zu.
     **/
    public void setAllValues() {
        editName.setText( wm.getDisplayName() );
        if ( !(wm.getString( PMWidget.ATTR_DESCRIPTION ) == "") ) {
            editBeschreibung.setText( wm.getString( PMWidget.ATTR_DESCRIPTION ) );
        } else
            editBeschreibung.setText( wm.getDisplayName() );

        editWert.setText( wm.getString( PMWidget.ATTR_FORMULA ) );
        cbOutput1.setSelected( (wm.getInt( PMWidget.ATTR_ANIMATION_VISIBLE ) != 0) ? true : false );
        switch ( wm.getInt( PMWidget.ATTR_SYMBOL_SIZE ) ) {
            case 0: rbSizeSmall.setSelected( true ); break;
            case 1: rbSizeMedium.setSelected( true ); break;
            case 2: rbSizeLarge.setSelected( true ); break;
        }
    }
}
