package de.uniwuerzburg.physik.pakma.model;

public class DocumentAccessEvent extends AccessEvent {
    public DocumentAccessEvent( Document source, int id, Model model ) {
        super( source, id, model );
    }

    public Document getDocument() {
        return (Document)getSource();
    }

    public Model getModel() {
        return (Model)getData();
    }

    public Object getKey() {
        return getData()!=null?((Model)getData()).getName():null;
    }
}
