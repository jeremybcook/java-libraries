package io.github.jeremybcook.nestedbuilder.objects;

import java.util.ArrayList;

import io.github.jeremybcook.nestedbuilder.NestedBuilder;

public class Person {
    private String            name;
    private Integer           age;
    private ArrayList<Person> children = new ArrayList<>();

    public String  getName()           { return name;                }
    public Integer getAge()            { return age;                 }
    public Integer getChildrenCount () { return children.size();     }
    public Person  getChild(int index) { return children.get(index); }

    public Person  getChildByName(String name) {
        for (Person child : children) {
            if (child.getName().equals(name)) {
                return child;
            }
        }
        return null;
    }

    private Person(Builder builder) {
        this.name     = builder.name;
        this.age      = builder.age;
        this.children = builder.children;
    }

    public static Builder builder() {
        return new Builder();
    }

    /*-----------------------------------------------------------------------*/
    // Builder
    /*-----------------------------------------------------------------------*/

    public static class Builder extends NestedBuilder<Person.Builder, Person> {
        private String            name;
        private Integer           age;
        private ArrayList<Person> children = new ArrayList<>();

        public Builder() {}

        public Person build() {
            Person obj = new Person(this);
            validate(obj);
            return obj;
        }

        private void validate(Person obj) {
            if (obj.getName() == null) {
                throw new IllegalArgumentException("Name is required");
            }
        }

        public Builder name(String name) {
            this.name = name;
            return this;
        }

        public Builder age(Integer age) {
            this.age = age;
            return this;
        }

        public Builder child(Person child) {
            children.add(child);
            return this;
        }

        /*-------------------------------------------------------------------*/
        // NestedBuilder
        /*-------------------------------------------------------------------*/

        public Person.Builder child() {
            return new Person.Builder().withParentBuilder(this, this::child);
        }
    }
}
