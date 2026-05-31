
from modules.simulator import ToySimulator

def main():
    simmer = ToySimulator()
    simmer.simulate()

    return simmer.cvp.pool


if __name__ == '__main__':
    main()
